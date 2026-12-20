#!/usr/bin/env python3
import sys
import os
import re
import json
import argparse
import tempfile

class TSContentMapperEngine:
    """
    محرك أتمتة لتحويل وتدقيق ملفات البيانات غير البرمجية (.sql, .json) 
    إلى أنواع بيانات صارمة (Strict TS Types) متوافقة مع Content Mapper API في TypeScript.
    """
    
    def parse_sql_to_ts(self, sql_content: str) -> str:
        tables = re.findall(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([`"\w]+)\s*\(([^;]+)\);', sql_content, re.IGNORECASE | re.DOTALL)
        ts_interfaces = []
        
        for table_name, body in tables:
            clean_table_name = table_name.replace('`', '').replace('"', '').capitalize()
            lines = body.strip().split('\n')
            fields = []
            
            for line in lines:
                line = line.strip().rstrip(',')
                if not line or line.upper().startswith(('PRIMARY', 'FOREIGN', 'KEY', 'CONSTRAINT', 'UNIQUE', 'INDEX')):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    col_name = parts[0].replace('`', '').replace('"', '')
                    col_type = parts[1].upper()
                    
                    ts_type = 'string'
                    if any(t in col_type for t in ['INT', 'FLOAT', 'DOUBLE', 'NUMERIC', 'DECIMAL', 'REAL']):
                        ts_type = 'number'
                    elif any(t in col_type for t in ['BOOL', 'BOOLEAN']):
                        ts_type = 'boolean'
                    elif 'JSON' in col_type:
                        ts_type = 'Record<string, unknown>'
                        
                    is_nullable = 'NOT NULL' not in line.upper()
                    optional_flag = "?" if is_nullable else ""
                    fields.append(f"  readonly {col_name}{optional_flag}: {ts_type};")
                    
            interface_code = f"export interface {clean_table_name}Content {{\n" + "\n".join(fields) + "\n}"
            ts_interfaces.append(interface_code)
            
        return "\n\n".join(ts_interfaces)

    def parse_json_to_ts(self, json_content: str, interface_name: str = "JsonContent") -> str:
        data = json.loads(json_content)
        fields = []
        
        if isinstance(data, dict):
            for k, v in data.items():
                val_type = type(v).__name__
                ts_type = 'string'
                if val_type in ['int', 'float']:
                    ts_type = 'number'
                elif val_type == 'bool':
                    ts_type = 'boolean'
                elif val_type == 'list':
                    ts_type = 'unknown[]'
                elif val_type == 'dict':
                    ts_type = 'Record<string, unknown>'
                elif v is None:
                    ts_type = 'null | unknown'
                    
                fields.append(f"  readonly {k}: {ts_type};")
                
        return f"export interface {interface_name} {{\n" + "\n".join(fields) + "\n}"

def run_self_test():
    print("=== [Self-Test Mode] Executing TS Content Mapper Engine Verification ===")
    engine = TSContentMapperEngine()
    
    # 1. Test SQL Schema Conversion
    sample_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY,
        username VARCHAR(50) NOT NULL,
        is_active BOOLEAN NOT NULL,
        metadata JSON
    );
    """
    ts_sql_output = engine.parse_sql_to_ts(sample_sql)
    print("\n[+] SQL Parsing Result:")
    print(ts_sql_output)
    
    assert "export interface UsersContent" in ts_sql_output, "Failed to parse table name"
    assert "readonly id?: number;" in ts_sql_output, "Failed to map int type"
    assert "readonly username: string;" in ts_sql_output, "Failed to map string NOT NULL type"
    assert "readonly is_active: boolean;" in ts_sql_output, "Failed to map boolean type"
    
    # 2. Test JSON Schema Conversion
    sample_json = '{"config_id": 101, "app_name": "SaaSApp", "debug_mode": false}'
    ts_json_output = engine.parse_json_to_ts(sample_json, "AppConfig")
    print("\n[+] JSON Parsing Result:")
    print(ts_json_output)
    
    assert "export interface AppConfig" in ts_json_output, "Failed to set JSON interface name"
    assert "readonly config_id: number;" in ts_json_output, "Failed to map JSON number"
    assert "readonly debug_mode: boolean;" in ts_json_output, "Failed to map JSON boolean"
    
    print("\n=== [SELF-TEST RESULT: SUCCESS] All assertions passed cleanly. ===")

def main():
    parser = argparse.ArgumentParser(description="TypeScript Content Mapper Schema Generator & Auditor Core")
    parser.add_argument("--file", help="Path to input SQL or JSON file")
    parser.add_argument("--type", choices=["sql", "json"], help="Explicit file type parser")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test mode")
    
    args = parser.parse_args()
    
    if args.self_test:
        run_self_test()
        sys.exit(0)
        
    if not args.file:
        parser.print_help()
        sys.exit(1)
        
    if not os.path.exists(args.file):
        print(f"Error: File not found -> {args.file}")
        sys.exit(1)
        
    engine = TSContentMapperEngine()
    with open(args.file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    file_type = args.type or ("sql" if args.file.endswith(".sql") else "json" if args.file.endswith(".json") else None)
    
    if file_type == "sql":
        output = engine.parse_sql_to_ts(content)
    elif file_type == "json":
        output = engine.parse_json_to_ts(content)
    else:
        print("Error: Unsupported file format. Please specify --type sql or --type json")
        sys.exit(1)
        
    print(output)

if __name__ == "__main__":
    main()

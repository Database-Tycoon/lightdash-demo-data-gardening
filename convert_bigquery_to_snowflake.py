import sqlglot
from pathlib import Path
import os
import re

def convert_sql_file(input_path, output_path):
    """
    Convert a BigQuery SQL file to Snowflake SQL using SQLGlot.
    """
    print(f"\nProcessing: {input_path}")
    
    # Read the original SQL file
    with open(input_path, 'r') as f:
        sql_content = f.read()
    
    # Extract dbt config block if present (keep it unchanged)
    dbt_config = ""
    sql_to_convert = sql_content
    
    if sql_content.strip().startswith('{{'):
        # Find the end of the config block
        lines = sql_content.split('\n')
        config_end = 0
        for i, line in enumerate(lines):
            if '}}' in line and 'config' in ''.join(lines[:i+1]):
                config_end = i + 1
                break
        
        if config_end > 0:
            dbt_config = '\n'.join(lines[:config_end]) + '\n\n'
            sql_to_convert = '\n'.join(lines[config_end:])
    
    # Store dbt references and replace them with placeholder table names
    dbt_refs = {}
    ref_pattern = r"{{\s*ref\('([^']+)'\)\s*}}"
    
    def replace_ref(match):
        table_name = match.group(1)
        placeholder = f"PLACEHOLDER_{table_name}"
        dbt_refs[placeholder] = match.group(0)
        return placeholder
    
    sql_with_placeholders = re.sub(ref_pattern, replace_ref, sql_to_convert)
    
    try:
        # Convert SQL from BigQuery to Snowflake
        converted_sql = sqlglot.transpile(
            sql_with_placeholders,
            read='bigquery',
            write='snowflake',
            pretty=True
        )[0]
        
        # Restore dbt references
        for placeholder, original_ref in dbt_refs.items():
            converted_sql = converted_sql.replace(placeholder, original_ref)
        
        # Combine dbt config with converted SQL
        final_sql = dbt_config + converted_sql
        
        # Write the converted SQL to output file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(final_sql)
        
        print(f"✓ Successfully converted to: {output_path}")
        return True
        
    except Exception as e:
        print(f"✗ Error converting {input_path}: {str(e)}")
        return False

def main():
    """
    Main function to convert all SQL files in dbt-bigquery/models to Snowflake.
    """
    # Define input and output directories
    input_dir = Path('dbt-bigquery/models')
    output_dir = Path('dbt-snowflake/models')
    
    # Find all SQL files in the models directory
    sql_files = list(input_dir.glob('*.sql'))
    
    if not sql_files:
        print("No SQL files found in dbt-bigquery/models")
        return
    
    print(f"Found {len(sql_files)} SQL file(s) to convert")
    print("=" * 60)
    
    # Convert each SQL file
    success_count = 0
    for sql_file in sql_files:
        output_file = output_dir / sql_file.name
        if convert_sql_file(sql_file, output_file):
            success_count += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"Conversion complete: {success_count}/{len(sql_files)} files converted successfully")
    
    # Copy over the YAML files as well (they don't need conversion)
    print("\nCopying YAML configuration files...")
    yaml_files = list(input_dir.glob('*.yml'))
    if yaml_files:
        os.makedirs(output_dir, exist_ok=True)
        for yaml_file in yaml_files:
            output_yaml = output_dir / yaml_file.name
            with open(yaml_file, 'r') as src, open(output_yaml, 'w') as dst:
                dst.write(src.read())
            print(f"✓ Copied: {yaml_file.name}")

if __name__ == "__main__":
    main()
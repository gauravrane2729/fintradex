import json
import os
from pathlib import Path

log_path = r"C:\Users\gaura\.gemini\antigravity\brain\d118350d-ed96-49cf-80ae-1e6269f7006e\.system_generated\logs\transcript_full.jsonl"
dest_dir = Path(r"E:\pythonproject\stock option scanner")

files = {}

with open(log_path, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            data = json.loads(line)
            if 'tool_calls' in data:
                for call in data['tool_calls']:
                    name = call.get('name', '')
                    args = call.get('args') or call.get('arguments') or {}
                    
                    target_file = args.get('TargetFile', '')
                    if not target_file or 'trading_dashboard' not in target_file:
                        continue
                        
                    rel_path = target_file.split('trading_dashboard')[-1].lstrip('\\/')
                    
                    if name == 'default_api:write_to_file' or name == 'write_to_file':
                        files[rel_path] = args.get('CodeContent', '').split('\n')
                        
                    elif name == 'default_api:replace_file_content' or name == 'replace_file_content':
                        if rel_path in files:
                            start = args.get('StartLine', 1)
                            end = args.get('EndLine', start)
                            replacement = args.get('ReplacementContent', '').split('\n')
                            files[rel_path] = files[rel_path][:start-1] + replacement + files[rel_path][end:]
                            
                    elif name == 'default_api:multi_replace_file_content' or name == 'multi_replace_file_content':
                        if rel_path in files:
                            chunks = args.get('ReplacementChunks', [])
                            if isinstance(chunks, str):
                                chunks = json.loads(chunks)
                            chunks.sort(key=lambda x: x.get('StartLine', 1), reverse=True)
                            for chunk in chunks:
                                start = chunk.get('StartLine', 1)
                                end = chunk.get('EndLine', start)
                                replacement = chunk.get('ReplacementContent', '').split('\n')
                                files[rel_path] = files[rel_path][:start-1] + replacement + files[rel_path][end:]


        except json.JSONDecodeError:
            pass

for rel_path, lines in files.items():
    if "test" in rel_path.lower(): continue
    full_path = dest_dir / rel_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
        
print("Successfully reconstructed:")
for p in files.keys():
    if "test" not in p.lower():
        print(f" - {p}")

import os
import re

dir_path = r"c:\Users\emman\OneDrive\Documents\updatedecomerce\marketplace2\app\src"

def process_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    orig = content

    # 1. >$ -> >€
    content = content.replace('>$', '>€')
    # 2. > $ -> > €
    content = content.replace('> $', '> €')
    
    # 3. Indented $...
    content = re.sub(r'^(\s*)\$', r'\1€', content, flags=re.MULTILINE)
    
    # 4. Literal template substitution prefix, like $${
    content = content.replace('$${', '€${')
    
    # 5. $ followed by a digit
    content = re.sub(r'\$([0-9])', r'€\1', content)
    
    # 6. Negative values
    content = content.replace(' -$', ' -€')
    content = content.replace('-$', '-€')

    # 7. Other specific replacements for literal texts
    content = content.replace('over $', 'over €')
    content = content.replace('From $', 'From €')
    content = content.replace('Starting at $', 'Starting at €')

    # Look for literal strings like `On orders over $50`
    
    if content != orig:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated {path}")

for root, dirs, files in os.walk(dir_path):
    for file in files:
        if file.endswith('.tsx') or file.endswith('.ts'):
            process_file(os.path.join(root, file))

print("Replacement complete.")

import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

raw = open('page.html', 'rb').read()
text = raw.replace(b'\r\r\n', b'\n').decode('utf-8', 'ignore')

idx = text.find('select-stores')
snippet = text[idx-200:idx+3000].encode('ascii', 'replace').decode('ascii')
sys.stdout.write(f"select-stores at index: {idx}\n{snippet}\n---\n")

# look for any JS variables with store arrays
store_arrays = re.findall(r'var\s+\w*[Ss]tore\w*\s*=\s*(\[.*?\]);', text, re.DOTALL)
sys.stdout.write(f"\nstore arrays: {len(store_arrays)}\n")
for s in store_arrays[:2]:
    sys.stdout.write(s[:500] + "\n")

# look for fetch/XHR calls to APIs
fetches = re.findall(r'fetch\(["\']([^"\']+)["\']', text)
sys.stdout.write(f"\nfetch calls: {fetches[:10]}\n")

xhr = re.findall(r'\.open\(["\']GET["\'],\s*["\']([^"\']+)["\']', text)
sys.stdout.write(f"\nXHR calls: {xhr[:10]}\n")
sys.stdout.flush()

import urllib.request
import uuid
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

filepath = 'tests/audio/crop_tests/cotton_pink_bollworm.wav'
boundary = uuid.uuid4().hex
with open(filepath, 'rb') as f:
    file_bytes = f.read()

parts = [
    f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="cotton_pink_bollworm.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode('utf-8'),
    file_bytes,
    f'\r\n--{boundary}--\r\n'.encode('utf-8')
]
body = b"".join(parts)

req = urllib.request.Request(
    'http://127.0.0.1:8000/api/pipeline/run',
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
    method='POST'
)

with urllib.request.urlopen(req, timeout=90) as resp:
    res = json.loads(resp.read().decode('utf-8'))
    print('ASR Transcript Telugu:', res.get('transcript_telugu'))
    print('Translated Query:', res.get('translated_query'))
    print('RAG Grounded:', res.get('answer_grounded'))
    print('Status:', res.get('status'))
    print('Sources:', [s.get('source_filename') for s in res.get('sources', [])])
    print('Telugu Answer:', res.get('answer_telugu', '')[:150])

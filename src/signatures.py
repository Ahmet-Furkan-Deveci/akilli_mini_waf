import re

# Her imza: kimlik, saldiri turu, onem derecesi, regex ve aciklama
SIGNATURES = [
    # ---------- SQL Injection ----------
    {"id": "SQLI-001", "type": "SQL Injection", "severity": "high", "enabled": True,
     "pattern": r"\bunion\s+(all\s+)?select\b",
     "description": "UNION SELECT ile veri cekme"},
    {"id": "SQLI-002", "type": "SQL Injection", "severity": "high", "enabled": True,
     "pattern": r"'\s*(or|and)\s+'?\w+'?\s*=\s*'?\w+",
     "description": "Tirnaktan sonra her zaman dogru kosul (' or 1=1)"},
    # DEGISTI (yanlis alarm duzeltmesi). Eski kalip:
    #   r";\s*(drop|delete|insert|update|truncate)\s+\w+"
    # "great product; update me" gibi normal yaziya takiliyordu.
    # Yeni kalip tam SQL komut yapisini ariyor.
    {"id": "SQLI-003", "type": "SQL Injection", "severity": "high", "enabled": True,
     "pattern": r";\s*(drop\s+(table|database)|delete\s+from|insert\s+into|update\s+\w+\s+set|truncate\s+table)\b",
     "description": "Noktali virgulden sonra tam SQL komutu"},
    {"id": "SQLI-004", "type": "SQL Injection", "severity": "medium", "enabled": True,
     "pattern": r"'\s*(--|#|/\*)",
     "description": "Tirnaktan sonra SQL yorumu ile sorguyu kesme"},

    # ---------- XSS ----------
    {"id": "XSS-001", "type": "XSS", "severity": "high", "enabled": True,
     "pattern": r"<\s*script\b",
     "description": "script etiketi"},
    {"id": "XSS-002", "type": "XSS", "severity": "high", "enabled": True,
     "pattern": r"\bon(error|load|mouseover|click|focus)\s*=",
     "description": "HTML olay nitelligiyle kod calistirma"},
    {"id": "XSS-003", "type": "XSS", "severity": "medium", "enabled": True,
     "pattern": r"java\s*script\s*:",
     "description": "javascript protokolu"},
    {"id": "XSS-004", "type": "XSS", "severity": "medium", "enabled": True,
     "pattern": r"<\s*(iframe|img|svg|object|embed)\b",
     "description": "Kod tasiyabilen HTML etiketleri"},

    # ---------- Path Traversal ----------
    {"id": "PT-001", "type": "Path Traversal", "severity": "high", "enabled": True,
     "pattern": r"(\.\./|\.\.\\)",
     "description": "Ust klasore cikma (../)"},
    {"id": "PT-002", "type": "Path Traversal", "severity": "high", "enabled": True,
     "pattern": r"(/etc/passwd|/etc/shadow|boot\.ini|win\.ini)",
     "description": "Hassas sistem dosyasi adi"},
    {"id": "PT-003", "type": "Path Traversal", "severity": "medium", "enabled": True,
     "pattern": r"(%2e%2e|\.\.%2f)",
     "description": "Cift kodlanmis ../ (bir decode sonrasi hala kodlu)"},
]

# Regex'leri bir kez derle (hizli olsun diye)
for sig in SIGNATURES:
    sig["regex"] = re.compile(sig["pattern"], re.IGNORECASE)
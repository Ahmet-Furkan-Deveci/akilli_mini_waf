import re

# Her imza: kimlik, saldırı türü, önem derecesi, regex ve açıklama
SIGNATURES = [
    # ---------- SQL Injection ----------
    {"id": "SQLI-001", "type": "SQL Injection", "severity": "high",
     "pattern": r"\bunion\s+(all\s+)?select\b",
     "description": "UNION SELECT ile veri çekme"},
    {"id": "SQLI-002", "type": "SQL Injection", "severity": "high",
     "pattern": r"'\s*(or|and)\s+'?\w+'?\s*=\s*'?\w+",
     "description": "Tırnaktan sonra her zaman doğru koşul (' or 1=1)"},
    {"id": "SQLI-003", "type": "SQL Injection", "severity": "high",
     "pattern": r";\s*(drop|delete|insert|update|truncate)\s+\w+",
     "description": "Noktalı virgülle ikinci SQL komutu ekleme"},
    {"id": "SQLI-004", "type": "SQL Injection", "severity": "medium",
     "pattern": r"'\s*(--|#|/\*)",
     "description": "Tırnaktan sonra SQL yorumu ile sorguyu kesme"},

    # ---------- XSS ----------
    {"id": "XSS-001", "type": "XSS", "severity": "high",
     "pattern": r"<\s*script\b",
     "description": "script etiketi"},
    {"id": "XSS-002", "type": "XSS", "severity": "high",
     "pattern": r"\bon(error|load|mouseover|click|focus)\s*=",
     "description": "HTML olay (event) niteliğiyle kod çalıştırma"},
    {"id": "XSS-003", "type": "XSS", "severity": "medium",
     "pattern": r"java\s*script\s*:",
     "description": "javascript protokolü"},
    {"id": "XSS-004", "type": "XSS", "severity": "medium",
     "pattern": r"<\s*(iframe|img|svg|object|embed)\b",
     "description": "Kod taşıyabilen HTML etiketleri"},

    # ---------- Path Traversal ----------
    {"id": "PT-001", "type": "Path Traversal", "severity": "high",
     "pattern": r"(\.\./|\.\.\\)",
     "description": "Üst klasöre çıkma (../)"},
    {"id": "PT-002", "type": "Path Traversal", "severity": "high",
     "pattern": r"(/etc/passwd|/etc/shadow|boot\.ini|win\.ini)",
     "description": "Hassas sistem dosyası adı"},
    {"id": "PT-003", "type": "Path Traversal", "severity": "medium",
     "pattern": r"(%2e%2e|\.\.%2f)",
     "description": "Çift kodlanmış ../ (decode sonrası hâlâ kodlu)"},
]

# Regex'leri bir kez derle (hızlı olsun diye)
for sig in SIGNATURES:
    sig["regex"] = re.compile(sig["pattern"], re.IGNORECASE)
from src.detector import scan

normal = {"method": "POST", "path": "/tienda1/publico/comentario.jsp", "query": "",
          "body": "comentario=Great+product%3B+update+me+when+it+is+back+in+stock"}
attack = {"method": "GET", "path": "/tienda1/publico/anadir.jsp",
          "query": "cantidad=%27%3B+DROP+TABLE+usuarios%3B+UPDATE+usuarios+SET+pass%3D1",
          "body": ""}

for name, req in [("NORMAL yorum", normal), ("GERÇEK saldırı", attack)]:
    ids = [m["signature_id"] + " -> " + m["matched_text"] for m in scan(req)]
    print(f"{name:15} : {ids if ids else 'temiz'}")
import re
from urllib.parse import urlsplit

# Bir isteğin başladığı satır: "GET http://... HTTP/1.1"
REQUEST_LINE = re.compile(r"^(GET|POST|PUT|DELETE|HEAD|OPTIONS|PATCH) (\S+) HTTP/\d\.\d$")


def parse_file(file_path):
    """CSIC dosyasını okur, her isteği bir sözlük olarak döndürür."""
    requests = []
    current = None    # şu an okuduğumuz istek
    in_body = False   # header'ları geçip body'ye geldik mi?

    with open(file_path, encoding="latin-1") as f:
        for raw_line in f:
            line = raw_line.rstrip("\r\n")

            match = REQUEST_LINE.match(line)
            if match:
                # Yeni istek başladı, öncekini listeye ekle
                if current:
                    requests.append(current)
                url = urlsplit(match.group(2))
                current = {
                    "method": match.group(1),
                    "path": url.path,
                    "query": url.query,
                    "body": "",
                }
                in_body = False
                continue

            if current is None:
                continue
            if line == "":
                in_body = True   # boş satır: header'lar bitti
                continue
            if in_body:
                current["body"] += line

    if current:
        requests.append(current)
    return requests


if __name__ == "__main__":
    reqs = parse_file("data/raw/anomalousTrafficTest.txt")
    print("Toplam istek:", len(reqs))
    print(reqs[0])
    print(reqs[1])
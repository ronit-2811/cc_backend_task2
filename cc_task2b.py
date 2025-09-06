import json
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

HOST_NAME = "localhost"
PORT_NUMBER = 8000

type_list=[]
matrix = {}
r = requests.get('https://pokeapi.co/api/v2/type/')
data = r.json()
types=data["results"]

for type in types:
    type_list.append(type["name"])

for defender in type_list:
    inner_dict = {}
    for attacker in type_list:
        inner_dict[attacker] = None
    matrix[defender] = inner_dict

for defender in type_list:
    r = requests.get(f'https://pokeapi.co/api/v2/type/{defender}',timeout=10)
    type_data = r.json()
    damage_relations = type_data["damage_relations"]

    for i in damage_relations['double_damage_from']:
        attacker = i['name']
        matrix[defender][attacker] = 2.0

    for j in damage_relations['half_damage_from']:
        attacker = j['name']
        matrix[defender][attacker] = 0.5

    for k in damage_relations['no_damage_from']:
        attacker = k['name']
        matrix[defender][attacker] = 0.0
print(matrix)

class TypeHandler(BaseHTTPRequestHandler):
    matrix = {}
    type_list = []

    def do_GET(self):
        parsed_url = urlparse(self.path)
        query_params = parse_qs(parsed_url.query)

        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()

        response_data = {}

        attacker = query_params.get('attacker', [None])[0]
        defender = query_params.get('defender', [None])[0]

        if attacker and defender:
            if defender in self.matrix and attacker in self.matrix[defender]:
                multiplier = self.matrix[defender][attacker]
                response_data = {
                    "attacker": attacker,
                    "defender": defender,
                    "multiplier": multiplier
                }
            else:
                response_data = {"error": "Invalid attacker or defender type."}

        elif defender:
            if defender in self.matrix:
                response_data = self.matrix[defender]
            else:
                response_data = {"error": "Invalid defender type."}

        elif attacker:
            if attacker in self.type_list:
                response_data = {
                    defender_type: self.matrix[defender_type][attacker]
                    for defender_type in self.type_list
                }
            else:
                response_data = {"error": "Invalid attacker type."}

        else:
            response_data = {"error": "Please provide query parameters."}

        self.wfile.write(json.dumps(response_data, indent=4).encode('utf-8'))


TypeHandler.matrix = matrix
TypeHandler.type_list = type_list
server_address = (HOST_NAME, PORT_NUMBER)
httpd = HTTPServer(server_address, TypeHandler)
httpd.serve_forever()
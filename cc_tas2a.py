import requests
import json
final_data={}
cont = open("pokemon.txt")
content = cont.read()
params = content.split("\n")
for param in params:
    r = requests.get(f"https://pokeapi.co/api/v2/pokemon/{param.lower()}")
    data = r.json()
    abilities = []
    for ability in data['abilities']:
        abilities.append(ability['ability']['name'])
    types = []
    for type in data['types']:
        types.append(type['type']['name'])
    r = requests.get(f"https://pokeapi.co/api/v2/pokemon-species/{param.lower()}")
    data = r.json()
    data = {
            "id": data["id"],
            "abilities": abilities,
            "types": types,
            "is_legendary": data["is_legendary"],
            "is_mythical": data["is_mythical"]
        }
    final_data[f"{param}"]=data
#print(json.dumps(final_data,indent=1))
with open("output.txt",'w') as file:
    file.write(json.dumps(final_data,indent=1))
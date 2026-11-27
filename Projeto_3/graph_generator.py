import json
from itertools import combinations
import networkx as nx
from pyvis.network import Network

def construcao_grafo (caminho_json, usar_apenas_componente_gigante=False):
    with open (caminho_json, "r", encoding="utf-8") as f:
        dados = json.load(f)

        G = nx.Graph()

        for item in dados:

            nome_musica = item.get("Música", "Desconhecida")
            artistas = item.get("Artistas",  "")
            lista_artistas = [a.strip() for a in artistas.split(",") if a.strip()]

            if len(lista_artistas) > 1:
                for a1, a2 in combinations(lista_artistas, 2):
                    if G.has_edge(a1, a2):
                        G[a1][a2]["weight"] += 1
                        G[a1][a2]["musicas"].append(nome_musica)
                    else:
                        G.add_edge(a1, a2, weight=1, musicas=[nome_musica])

        if usar_apenas_componente_gigante and len(G) > 0:
            maior_cc = max(nx.connected_components(G), key=len)
            G = G.subgraph(maior_cc).copy()

        for node in G.nodes():
            grau = G.degree(node)
            peso = G.degree(node, weight="weight")
            G.nodes[node]["label"] = node
            G.nodes[node]["title"] = (
                f"Artista: {node}\n"
                f"Parceiros distintos (Grau): {grau}\n"
                f"Total de Feats (Peso): {peso}"
            )
            G.nodes[node]["size"] = 8 + (grau * 1.5)
            G.nodes[node]["value"] = grau

        for u, v, d in G.edges(data=True):
            total_musicas = len(d["musicas"])
            exemplos = ", ". join(d["musicas"][:5])
            if total_musicas > 5:
                exemplos += "..."
            d["title"] = f"Peso: {d['weight']} música(s) juntos\nFaixas: {exemplos}"
            d["musicas"] = exemplos

    return G


def salvar_visualizacao(G, arquivo_html="grafo_artistas.html"):
    net = Network(
        height="850px",
        width="100%",
        bgcolor="#1e1e1e",
        font_color="white",
        select_menu=True
    )
    net.from_nx(G)
    net.force_atlas_2based(
        gravity=-50,
        central_gravity=0.01,
        spring_length=100,
        spring_strength=0.08
    )
    net.show_buttons(filter_=['physics'])

    # Gera o HTML e força a gravação em UTF-8 para não dar erro no Windows
    html_content = net.generate_html()
    with open(arquivo_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Visualização salva com sucesso em: {arquivo_html}")


if __name__ == "__main__":
    # Grafo completo
    G = construcao_grafo("musicas.json", usar_apenas_componente_gigante=False)

    print(f"Total de Artistas (Vértices com pelo menos 1 parceria): {G.number_of_nodes()}")
    print(f"Total de Parcerias Distintas (Arestas): {G.number_of_edges()}")

    if len(G) > 0:
        maior_cc = max(nx.connected_components(G), key=len)
        print(f"Tamanho do Maior Componente Conectado: {len(maior_cc)} vértices")

        # Dica: Gera também um HTML só do Componente Gigante (fica muito mais leve e rápido no navegador!)
        G_gigante = G.subgraph(maior_cc).copy()
        salvar_visualizacao(G_gigante, "grafo_componente_gigante.html")

    salvar_visualizacao(G, "grafo_completo.html")
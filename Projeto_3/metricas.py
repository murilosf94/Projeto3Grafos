import random
from collections import Counter
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt

from graph_generator import construcao_grafo

random.seed(42)
np.random.seed(42)

def metricas_rede(G, nome):
    if not nx.is_connected(G):
        cc = max(nx.connected_components(G), key=len)
        G_conn = G.subgraph(cc)
    else:
        G_conn = G

    N = G.number_of_nodes()
    E = G.number_of_edges()
    graus = [d for _, d in G.degree()]
    k_medio = np.mean(graus)
    clustering = nx.average_clustering(G)
    caminho_medio = nx.average_shortest_path_length(G_conn)
    diametro = nx.diameter(G_conn)
    assortatividade = nx.degree_assortativity_coefficient(G)

    return {
        "Rede": nome,
        "N": N,
        "E": E,
        "<k>": round(float(k_medio), 2),
        "Clustering (C)": round(float(clustering), 4),
        "Caminho Médio (L)": round(float(caminho_medio), 2),
        "Diâmetro (D)": diametro,
        "Assortatividade (r)": round(float(assortatividade), 4)
    }

def simular_robustez(G, passos=25):
    N_inicial = G.number_of_nodes()
    fracoes_removidas = np.linspace(0, 0.5, passos)

    tam_gigante_falha = []
    tam_gigante_ataque = []

    nos_ordenados_ataque = [n for n, d in sorted(G.degree(), key=lambda x: x[1], reverse=True)]
    nos_aleatorios = list (G.nodes())
    random.shuffle(nos_aleatorios)

    for f in fracoes_removidas:
        qtd_remover = int(f * N_inicial)

        G_f = G.copy()
        G_f.remove_nodes_from(nos_aleatorios[:qtd_remover])
        maior_f = len(max(nx.connected_components(G_f), key=len)) if len(G_f) > 0 else 0
        tam_gigante_falha.append(maior_f / N_inicial)

        G_a = G.copy()
        G_a.remove_nodes_from(nos_ordenados_ataque[:qtd_remover])
        maior_a = len(max(nx.connected_components(G_a), key=len)) if len(G_a) > 0 else 0
        tam_gigante_ataque.append(maior_a / N_inicial)

    return fracoes_removidas * 100, tam_gigante_falha, tam_gigante_ataque

if __name__ == "__main__":
    G_completo = construcao_grafo("musicas.json")

    maior_cc = max(nx.connected_components(G_completo), key=len)
    G_LCC = G_completo.subgraph(maior_cc).copy()

    N = G_LCC.number_of_nodes()
    E = G_LCC.number_of_edges()
    k_medio = (2 * E) / N

    G_er = nx.gnm_random_graph(N, E, seed=42)

    k_ws = max(2, int(round(k_medio)))
    if k_ws % 2 != 0:
        k_ws += 1
    G_ws = nx.watts_strogatz_graph(N, k_ws, p=0.1, seed=42)

    m_ba = max(1, int(round(k_medio / 2)))
    G_ba = nx.barabasi_albert_graph(N, m_ba, seed=42)

    # Comparação de Métricas
    print("\n=== TABELA COMPARATIVA: REDE REAL vs SINTÉTICAS ===")
    resultados = [
        metricas_rede(G_LCC, "Real (Componente Gigante)"),
        metricas_rede(G_er, "Aleatório (Erdős-Rényi)"),
        metricas_rede(G_ws, "Small-World (Watts-Strogatz)"),
        metricas_rede(G_ba, "Livre de Escala (Barabási-Albert)")
    ]
    for r in resultados:
        print(r)

    # Top 5 Vértices Mais Importantes
    print("\n=== TOP 5 VÉRTICES MAIS IMPORTANTES (COMPONENTE GIGANTE) ===")
    grau_dict = dict(G_LCC.degree())
    forca_dict = dict(G_LCC.degree(weight="weight"))
    betweenness_dict = nx.betweenness_centrality(G_LCC)
    closeness_dict = nx.closeness_centrality(G_LCC)
    pagerank_dict = nx.pagerank(G_LCC, weight="weight")

    print("\n-> Maior Grau (Mais parceiros distintos - Hubs):")
    for n, v in sorted(grau_dict.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   {n}: {v} parceiros (Total de feats: {forca_dict[n]})")

    print("\n-> Maior Intermediação (Betweenness - Pontes entre comunidades):")
    for n, v in sorted(betweenness_dict.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   {n}: {v:.4f} (Grau: {grau_dict[n]})")

    print("\n-> Maior Proximidade (Closeness - Centro topológico da rede):")
    for n, v in sorted(closeness_dict.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   {n}: {v:.4f}")

    print("\n-> Maior PageRank Ponderado (Influência global considerando peso):")
    for n, v in sorted(pagerank_dict.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   {n}: {v:.4f}")

    # Geração dos 4 Gráficos
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # GRÁFICO 1: Distribuição de Grau
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    graus_reais = [d for _, d in G_LCC.degree()]
    ax1.hist(graus_reais, bins=30, color="#1DB954", edgecolor="black", alpha=0.8)
    ax1.set_title("Distribuição de Grau - Escala Linear (Rede Real)")
    ax1.set_xlabel("Grau (k)")
    ax1.set_ylabel("Quantidade de Artistas")

    for grafo, nome, cor, marcador in [
        (G_LCC, "Real (Spotify)", "#1DB954", "o"),
        (G_ba, "Barabási-Albert (Livre de Escala)", "#E91E63", "s"),
        (G_er, "Erdős-Rényi (Aleatório)", "#2196F3", "^")
    ]:
        contagem = Counter([d for _, d in grafo.degree()])
        k_vals = sorted(contagem.keys())
        p_k = [contagem[k] / grafo.number_of_nodes() for k in k_vals]
        ax2.loglog(k_vals, p_k, marker=marcador, linestyle="none", label=nome, color=cor, alpha=0.8)

    ax2.set_title("Distribuição de Grau em Escala Log-Log P(k)")
    ax2.set_xlabel("Log(k) - Grau")
    ax2.set_ylabel("Log P(k) - Probabilidade")
    ax2.legend()
    plt.tight_layout()
    plt.savefig("1_distribuicao_grau.png", dpi=300)

    # GRÁFICO 2: Clusterização Local vs Grau
    fig, ax = plt.subplots(figsize=(8, 5))
    clustering_local = nx.clustering(G_LCC)
    ax.scatter(
        [grau_dict[n] for n in G_LCC.nodes()],
        [clustering_local[n] for n in G_LCC.nodes()],
        color="#9C27B0", alpha=0.5, edgecolors="k"
    )
    ax.set_xscale("log")
    ax.set_title("Métrica 2: Coeficiente de Clusterização Local vs. Grau (Escala Log)")
    ax.set_xlabel("Grau (k) [Escala Log]")
    ax.set_ylabel("Clusterização Local C(i)")
    plt.tight_layout()
    plt.savefig("2_clustering_por_grau.png", dpi=300)

    # GRÁFICO 3: Betweenness vs Grau
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(
        [grau_dict[n] for n in G_LCC.nodes()],
        [betweenness_dict[n] for n in G_LCC.nodes()],
        color="#FF9800", alpha=0.6, edgecolors="k"
    )
    ax.set_title("Métrica 3: Centralidade de Intermediação (Betweenness) vs. Grau")
    ax.set_xlabel("Grau (k)")
    ax.set_ylabel("Betweenness Centrality")
    plt.tight_layout()
    plt.savefig("3_betweenness_vs_grau.png", dpi=300)

    # GRÁFICO 4: Robustez
    fig, ax = plt.subplots(figsize=(8, 5))
    perc_rem, falha, ataque = simular_robustez(G_LCC)
    ax.plot(perc_rem, falha, marker="o", label="Falha Aleatória", color="#2196F3", linewidth=2)
    ax.plot(perc_rem, ataque, marker="s", label="Ataque Direcionado (Hubs)", color="#F44336", linewidth=2)
    ax.set_title("Métrica 4: Robustez da Rede (Tamanho relativo do Componente Gigante)")
    ax.set_xlabel("% de Vértices Removidos")
    ax.set_ylabel("Fração restante no Componente Gigante (S)")
    ax.legend()
    plt.tight_layout()
    plt.savefig("4_robustez_rede.png", dpi=300)

    print("\nSucesso! Os 4 gráficos foram salvos na pasta do projeto.")





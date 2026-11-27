import os
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd

load_dotenv()

CLIENT_ID = os.getenv("SPOTFY_CLIENT_ID")
SPOTFY_SECRET = os.getenv("SPOTFY_SECRET")
REDIRECT_URI = os.getenv("SPOTFY_REDIRECT_URI")

auth_manager = SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=SPOTFY_SECRET,
    redirect_uri=REDIRECT_URI,
    scope="playlist-read-private playlist-read-collaborative"
)

sp = spotipy.Spotify(auth_manager=auth_manager)


def coletar_musicas_playlist(playlist_id):
    musicas = []

    resultados = sp.playlist_items(playlist_id, market="BR")
    tracks = resultados.get('items', [])

    while resultados['next']:
        resultados = sp.next(resultados)
        tracks.extend(resultados.get('items', []))

    print(f"Total de itens brutos encontrados na playlist: {len(tracks)}")
    if tracks:
        print(f"Chaves disponíveis no primeiro item: {list(tracks[0].keys())}")

    for item in tracks:
        if not item:
            continue

        # Tenta pegar 'track'; se não existir na nova rota, pega 'item' ou o próprio dicionário
        track = item.get('track') or item.get('item') or item

        # Se ainda assim não tiver o campo 'name', pula
        if not isinstance(track, dict) or 'name' not in track:
            continue

        nome_musica = track.get('name')
        track_id = track.get('id')

        album = track.get('album', {})
        album_nome = album.get('name') if album else None
        data_lancamento = album.get('release_date') if album else None

        artistas = [artista['name'] for artista in track.get('artists', []) if 'name' in artista]

        musicas.append({
            'Track ID': track_id,
            'Música': nome_musica,
            'Artistas': ", ".join(artistas),
            'Álbum': album_nome,
            'Lançamento': data_lancamento
        })

    return pd.DataFrame(musicas)

PLAYLIST_ID = "https://open.spotify.com/playlist/51XfY0QDlWLmL40ClOxLpg?si=208a4ee10d764602"

df = coletar_musicas_playlist(PLAYLIST_ID)
print(df.head())

df.to_json("musicas.json", orient="records", indent=4, force_ascii=False)
print("Arquivo musicas.json criado com sucesso!")
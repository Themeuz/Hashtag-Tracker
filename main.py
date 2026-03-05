from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
import sqlite3

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

YOUTUBE_API_KEY = "AIzaSyAYE-HCWX6LUL5Cg6P9QxPRPuRCTnSnuDE"


def inicializar_banco():

    conexao = sqlite3.connect("tracker.db")
    cursor = conexao.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico_hashtags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hashtag TEXT,
            titulo TEXT,
            canal TEXT,
            link TEXT
        )
    ''')
    conexao.commit()
    conexao.close()

inicializar_banco()

@app.get("/")
def ler_raiz():
    return {"status": "Tech Lead, o servidor e o banco estão no ar!", "projeto": "Obsidian Trends"}

@app.get("/track/{hashtag}")
async def track_hashtag(hashtag: str):
    
    hashtag_limpa = hashtag.lower().replace("#", "")
    url = "https://www.googleapis.com/youtube/v3/search"
    
    params = {
        "part": "snippet",
        "q": f"#{hashtag_limpa}",
        "type": "video",
        "maxResults": 5,
        "key": YOUTUBE_API_KEY
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        dados_youtube = response.json()
    
    videos_limpos = []
    
    conexao = sqlite3.connect("tracker.db")
    cursor = conexao.cursor()
    
    for item in dados_youtube.get("items", []):
        video_id = item["id"]["videoId"]
        titulo = item["snippet"]["title"]
        canal = item["snippet"]["channelTitle"]
        link_video = f"https://www.youtube.com/watch?v={video_id}"
        
        video_formatado = {
            "plataforma": "YouTube",
            "titulo": titulo,
            "canal": canal,
            "link": link_video,
            "thumbnail": item["snippet"]["thumbnails"]["high"]["url"],
            "data": item["snippet"]["publishedAt"]
        }
        
        videos_limpos.append(video_formatado)
        
        cursor.execute('''
            INSERT INTO historico_hashtags (hashtag, titulo, canal, link)
            VALUES (?, ?, ?, ?)
        ''', (hashtag_limpa, titulo, canal, link_video))

    conexao.commit()
    conexao.close()

    return {
        "alvo": f"#{hashtag_limpa}",
        "mensagem": "Dados buscados no YouTube e salvos no Banco de Dados com sucesso!",
        "resultados": videos_limpos
    }

@app.get("/historico")
def ver_historico():
    conexao = sqlite3.connect("tracker.db")
    cursor = conexao.cursor()
    
 
    cursor.execute("SELECT * FROM historico_hashtags")
    dados = cursor.fetchall()
    
    conexao.close()
    
    historico_formatado = []
    for linha in dados:
        historico_formatado.append({
            "id": linha[0],
            "hashtag": linha[1],
            "titulo": linha[2],
            "canal": linha[3],
            "link": linha[4]
        })
        
    return {"total_salvo": len(historico_formatado), "historico": historico_formatado}
    
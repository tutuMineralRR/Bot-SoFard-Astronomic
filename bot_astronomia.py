import discord
from discord.ext import commands
import requests
import pyttsx3
import random
import json
import os
import asyncio
import datetime
from datetime import datetime as dt
import math

# ==========================================
# 🎤 INICIALIZAÇÃO DO TTS
# ==========================================

engine = pyttsx3.init()
engine.setProperty("Volume", 1.0)
engine.setProperty("rate", 130)

# ==========================================
# 🔧 FUNÇÃO PARA TROCAR A VOZ (CORRIGIDA - MAIS SEGURA)
# ==========================================

def definir_voz(genero="feminina"):
    """Define se a voz vai ser masculina ou feminina em português."""
    try:
        vozes = engine.getProperty('voices')
        
        if not vozes or len(vozes) == 0:
            print("⚠️ Nenhuma voz disponível no sistema.")
            return False
        
        palavras_portugues = ["portuguese", "português", "brazil", "brasil", "pt", "br"]
        palavras_femininas = ["female", "feminino", "zira", "maria", "helena"]
        palavras_masculinas = ["male", "masculino", "joão", "pedro", "antonio"]
        
        # Primeiro, tenta encontrar voz em português do gênero solicitado
        for voz in vozes:
            nome = voz.name.lower()
            is_pt = any(p in nome for p in palavras_portugues)
            
            if genero == "feminina" and is_pt:
                if any(p in nome for p in palavras_femininas):
                    engine.setProperty('voice', voz.id)
                    print(f"✅ Voz feminina em português: {voz.name}")
                    return True
            elif genero == "masculina" and is_pt:
                if any(p in nome for p in palavras_masculinas):
                    engine.setProperty('voice', voz.id)
                    print(f"✅ Voz masculina em português: {voz.name}")
                    return True
        
        # Fallback: qualquer voz do gênero (sem ser em português)
        for voz in vozes:
            nome = voz.name.lower()
            if genero == "feminina" and any(p in nome for p in palavras_femininas):
                engine.setProperty('voice', voz.id)
                print(f"✅ Voz feminina (fallback): {voz.name}")
                return True
            elif genero == "masculina" and any(p in nome for p in palavras_masculinas):
                engine.setProperty('voice', voz.id)
                print(f"✅ Voz masculina (fallback): {voz.name}")
                return True
        
        # Fallback final: primeira voz disponível
        engine.setProperty('voice', vozes[0].id)
        print(f"✅ Voz padrão (fallback): {vozes[0].name}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao definir voz: {e}")
        return False

# ==========================================
# 📁 SISTEMA DE ARQUIVOS (DADOS DOS USUÁRIOS)
# ==========================================

ARQUIVO_PREFERENCIAS = "preferencias_voz.json"
ARQUIVO_HISTORICO = "historico_usuarios.json"
ARQUIVO_REPUTACAO = "reputacao.json"
ARQUIVO_FEEDBACK = "feedback.json"

def carregar_json(arquivo):
    """Carrega um arquivo JSON de forma segura."""
    if os.path.exists(arquivo):
        try:
            with open(arquivo, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def salvar_json(arquivo, dados):
    """Salva dados em um arquivo JSON."""
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def carregar_preferencias():
    """Carrega as preferências de voz dos usuários."""
    return carregar_json(ARQUIVO_PREFERENCIAS)

def salvar_preferencias(preferencias):
    """Salva as preferências de voz dos usuários."""
    salvar_json(ARQUIVO_PREFERENCIAS, preferencias)

def atualizar_historico(user_id, comando):
    """Registra o uso de um comando pelo usuário."""
    historico = carregar_json(ARQUIVO_HISTORICO)
    user_id = str(user_id)
    
    if user_id not in historico:
        historico[user_id] = {"comandos": {}, "total": 0}
    
    historico[user_id]["comandos"][comando] = historico[user_id]["comandos"].get(comando, 0) + 1
    historico[user_id]["total"] += 1
    
    salvar_json(ARQUIVO_HISTORICO, historico)

def atualizar_reputacao(user_id, pontos):
    """Atualiza a reputação do usuário."""
    reputacao = carregar_json(ARQUIVO_REPUTACAO)
    user_id = str(user_id)
    
    reputacao[user_id] = reputacao.get(user_id, 0) + pontos
    salvar_json(ARQUIVO_REPUTACAO, reputacao)

def salvar_feedback(user_id, comentario):
    """Salva feedback do usuário."""
    feedback = carregar_json(ARQUIVO_FEEDBACK)
    feedback[str(user_id)] = {
        "comentario": comentario,
        "data": dt.now().strftime("%d/%m/%Y %H:%M")
    }
    salvar_json(ARQUIVO_FEEDBACK, feedback)

# ==========================================
# 🎤 FUNÇÃO DE VOZ (CORRIGIDA - MAIS ROBUSTA)
# ==========================================

def speak(text: str, user_id: str = None):
    """Fala o texto em português se o usuário tiver a voz ativada."""
    try:
        if user_id:
            preferencias = carregar_preferencias()
            user_pref = preferencias.get(str(user_id), {})
            
            if not user_pref.get("ativada", True):
                return
            
            genero = user_pref.get("genero", "feminina")
            definir_voz(genero)
        else:
            definir_voz("feminina")
        
        engine.setProperty("Volume", 0.8)
        engine.setProperty("rate", 130)
        engine.say(text)
        engine.runAndWait()
        
    except Exception as e:
        print(f"⚠️ Erro na voz: {e}")
        # Não faz nada - o bot só não fala, mas não quebra

# ==========================================
# Inicializando o bot
# ==========================================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="SF", intents=intents)

# ==========================================
# 🔑 CHAVE DA API DA NASA
# ==========================================

NASA_API_KEY = "DEMO_KEY"

# ==========================================
# 🌌 BANCO DE CONHECIMENTO ASTRONÔMICO
# ==========================================

CONHECIMENTO_ASTRONOMICO = {
    "sistema_solar": {
        "sol": "🌞 O Sol é uma estrela anã amarela localizada no centro do Sistema Solar. \n\n📏 Diâmetro: 1.391.000 km\n🔥 Temperatura na superfície: 5.500°C\n💥 Temperatura no núcleo: 15.000.000°C\n🔄 Rotação: 25 dias",
        "mercurio": "☿ Mercúrio é o menor planeta do Sistema Solar e o mais próximo do Sol. \n\n📏 Distância do Sol: 58 milhões km\n🌡️ Temperatura: -180°C a 430°C\n🔄 Rotação: 58,6 dias\n📅 Ano: 88 dias",
        "venus": "♀ Vênus é o planeta mais quente do Sistema Solar e tem rotação invertida. \n\n📏 Distância do Sol: 108 milhões km\n🌡️ Temperatura: 465°C\n🔄 Rotação: 243 dias (invertida)\n📅 Ano: 225 dias",
        "terra": "🌍 Terra é o único planeta conhecido com vida. \n\n📏 Distância do Sol: 150 milhões km\n🌡️ Temperatura: -89°C a 57°C\n🔄 Rotação: 24 horas\n📅 Ano: 365,25 dias\n🌙 Luas: 1",
        "marte": "🔴 Marte é conhecido como o 'Planeta Vermelho'. \n\n📏 Distância do Sol: 228 milhões km\n🌡️ Temperatura: -140°C a 20°C\n🔄 Rotação: 24,6 horas\n📅 Ano: 687 dias\n🌙 Luas: 2 (Fobos e Deimos)",
        "jupiter": "🪐 Júpiter é o maior planeta do Sistema Solar. \n\n📏 Distância do Sol: 778 milhões km\n🌡️ Temperatura: -110°C\n🔄 Rotação: 9,9 horas\n📅 Ano: 11,86 anos\n🌙 Luas: 95 conhecidas",
        "saturno": "🪐 Saturno é conhecido por seus anéis. \n\n📏 Distância do Sol: 1,43 bilhão km\n🌡️ Temperatura: -140°C\n🔄 Rotação: 10,7 horas\n📅 Ano: 29,46 anos\n🌙 Luas: 146 conhecidas",
        "urano": "⛅ Urano tem rotação inclinada e anéis escuros. \n\n📏 Distância do Sol: 2,87 bilhões km\n🌡️ Temperatura: -195°C\n🔄 Rotação: 17,2 horas\n📅 Ano: 84 anos\n🌙 Luas: 27 conhecidas",
        "netuno": "🌊 Netuno é o planeta mais distante do Sol. \n\n📏 Distância do Sol: 4,5 bilhões km\n🌡️ Temperatura: -200°C\n🔄 Rotação: 16,1 horas\n📅 Ano: 165 anos\n🌙 Luas: 16 conhecidas",
        "plutao": "⛰️ Plutão é um planeta anão no Cinturão de Kuiper. \n\n📏 Distância do Sol: 5,9 bilhões km\n🌡️ Temperatura: -230°C\n🔄 Rotação: 6,4 dias\n📅 Ano: 248 anos\n🌙 Luas: 5 conhecidas"
    },
    "galaxias": {
        "via_lactea": "🌌 A Via Láctea é uma galáxia espiral que contém entre 200 e 400 bilhões de estrelas.\n\n📏 Diâmetro: 100.000 anos-luz\n🌀 Tipo: Espiral barrada\n⭐ Estrelas: 200-400 bilhões\n📍 Localização: Grupo Local\n🔄 Rotação: 1 volta a cada 225 milhões de anos",
        "andromeda": "🌠 Andrômeda (M31) é a galáxia espiral mais próxima da Via Láctea.\n\n📏 Distância: 2,5 milhões de anos-luz\n⭐ Estrelas: 1 trilhão\n🌀 Tipo: Espiral\n🔭 Visível a olho nu",
        "sombrero": "🪄 A Galáxia do Sombrero (M104) é uma galáxia espiral com um núcleo brilhante.\n\n📏 Distância: 28 milhões de anos-luz\n🌀 Tipo: Espiral\n⭐ Estrelas: 100 bilhões"
    },
    "fenomenos": {
        "buraco_negro": "🕳️ Buracos negros são regiões do espaço com gravidade tão forte que nem a luz escapa.\n\n📏 Tipos: Estelares, Supermassivos\n💥 O buraco negro no centro da Via Láctea tem 4,1 milhões de massas solares\n🌀 O horizonte de eventos é o 'ponto de não retorno'",
        "supernova": "💥 Supernova é a explosão de uma estrela massiva no final de sua vida.\n\n⭐ Pode brilhar tanto quanto uma galáxia inteira\n🌌 Libera elementos pesados como ferro, ouro e platina",
        "aurora": "🌅 Auroras são fenômenos luminosos causados por partículas do Sol na atmosfera.\n\n🟢 Aurora Boreal: Hemisfério Norte\n🔴 Aurora Austral: Hemisfério Sul\n🌞 Causadas pelo vento solar",
        "eclipse": "🌑 Eclipse ocorre quando um corpo celeste bloqueia a luz de outro.\n\n☀️ Eclipse Solar: Lua bloqueia o Sol\n🌙 Eclipse Lunar: Terra bloqueia a Lua",
        "cometa": "☄️ Cometas são corpos gelados que orbitam o Sol com caudas de poeira e gás.\n\n❄️ Núcleo: Gelo, poeira e rochas\n🔄 Período: 75-76 anos (Halley)"
    }
}

# ==========================================
# 📚 FATOS ASTRONÔMICOS EXPANDIDOS
# ==========================================

FATOS_ASTRONOMIA_EXPANDIDOS = [
    {"palavra": "estrelas", "fato": "🌞 O Sol é uma estrela anã amarela que contém 99,8% de toda a massa do Sistema Solar!"},
    {"palavra": "estrelas", "fato": "⭐ Betelgeuse, na constelação de Órion, é 1.000 vezes maior que o Sol!"},
    {"palavra": "galaxias", "fato": "🌌 A Via Láctea está se movendo em direção a Andrômeda a 400.000 km/h!"},
    {"palavra": "galaxias", "fato": "🌠 Existem mais de 2 trilhões de galáxias no universo observável!"},
    {"palavra": "planetas", "fato": "🪐 Saturno tem 146 luas conhecidas, sendo Titã a maior!"},
    {"palavra": "planetas", "fato": "🔴 O Monte Olimpo em Marte tem 21,9 km de altura!"},
    {"palavra": "luas", "fato": "🌙 A Lua está se afastando 3,8 cm por ano da Terra!"},
    {"palavra": "buracos_negros", "fato": "🕳️ O buraco negro mais massivo tem 40 bilhões de massas solares!"},
    {"palavra": "missoes", "fato": "🚀 A Voyager 1 está a 23 bilhões de km da Terra!"},
    {"palavra": "fenomenos", "fato": "🌠 100 toneladas de poeira cósmica chegam à Terra todos os dias!"},
    {"palavra": "universo", "fato": "🌌 Existem 1 trilhão de trilhões de estrelas no universo!"},
    {"palavra": "universo", "fato": "💥 95% do universo é feito de matéria escura e energia escura!"}
]

# ==========================================
# 🚀 FUNÇÕES DA NASA
# ==========================================

def get_apod():
    url = f"https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return {
            "titulo": data.get("title", "Sem título"),
            "explicacao": data.get("explanation", "Sem explicação."),
            "imagem": data.get("url", ""),
            "data": data.get("date", "Data desconhecida")
        }
    except:
        return None

def get_iss_location():
    try:
        response = requests.get("http://api.open-notify.org/iss-now.json")
        response.raise_for_status()
        data = response.json()
        if data.get('message') == 'success':
            posicao = data['iss_position']
            return {"latitude": posicao['latitude'], "longitude": posicao['longitude']}
        return None
    except:
        return None

# ==========================================
# 🎤 COMANDO DE CONFIGURAÇÃO DE VOZ
# ==========================================

@bot.command()
async def config(ctx):
    user_id = str(ctx.author.id)
    preferencias = carregar_preferencias()
    user_pref = preferencias.get(user_id, {})
    status_atual = user_pref.get("ativada", True)
    genero_atual = user_pref.get("genero", "feminina")
    
    embed = discord.Embed(
        title="🔊 Configuração de Voz",
        description=f"**Status atual:** {'✅ ATIVADA' if status_atual else '❌ DESATIVADA'} ({genero_atual.capitalize()})\n\n"
                    "**Escolha uma opção:**\n"
                    "**1️⃣** `ativar` ou `1` → Ativar voz\n"
                    "**2️⃣** `desativar` ou `2` → Desativar voz\n"
                    "**3️⃣** `cancelar` ou `3` → Manter configuração",
        color=discord.Color.purple()
    )
    await ctx.send(embed=embed)
    
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel
    
    try:
        resposta = await bot.wait_for('message', timeout=30.0, check=check)
        opcao = resposta.content.lower().strip()
        
        if opcao in ["desativar", "2"]:
            preferencias[user_id] = {"ativada": False, "genero": genero_atual}
            salvar_preferencias(preferencias)
            await ctx.send(f"🔇 Voz DESATIVADA para você, {ctx.author.mention}!")
            return
        
        elif opcao in ["cancelar", "3"]:
            await ctx.send(f"⏹️ Configuração mantida.")
            return
        
        elif opcao in ["ativar", "1"]:
            embed2 = discord.Embed(
                title="🎤 Escolha o tipo de voz",
                description="**1️⃣** `feminina` ou `1` → Voz feminina\n"
                            "**2️⃣** `masculina` ou `2` → Voz masculina\n"
                            "**3️⃣** `cancelar` ou `3` → Manter",
                color=discord.Color.purple()
            )
            await ctx.send(embed=embed2)
            
            try:
                resposta2 = await bot.wait_for('message', timeout=30.0, check=check)
                opcao2 = resposta2.content.lower().strip()
                
                if opcao2 in ["feminina", "1"]:
                    preferencias[user_id] = {"ativada": True, "genero": "feminina"}
                    salvar_preferencias(preferencias)
                    await ctx.send(f"✅ Voz ATIVADA (feminina) para você, {ctx.author.mention}!")
                    return
                
                elif opcao2 in ["masculina", "2"]:
                    preferencias[user_id] = {"ativada": True, "genero": "masculina"}
                    salvar_preferencias(preferencias)
                    await ctx.send(f"✅ Voz ATIVADA (masculina) para você, {ctx.author.mention}!")
                    return
                
                elif opcao2 in ["cancelar", "3"]:
                    await ctx.send(f"⏹️ Configuração mantida.")
                    return
                
                else:
                    await ctx.send("❌ Opção inválida!")
                    
            except:
                await ctx.send("⏰ Tempo esgotado!")
                return
        
        else:
            await ctx.send("❌ Opção inválida!")
            
    except:
        await ctx.send("⏰ Tempo esgotado!")

# ==========================================
# 🎮 COMANDOS DO ASTROBOT 
# ==========================================

@bot.command()
async def oi(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "oi")
    atualizar_reputacao(user_id, 1)
    
    embed = discord.Embed(
        title="🛸 Olá, Explorador do Cosmos!",
        description=f"👋 Bem-vindo(a) ao **AstroBot**, {ctx.author.mention}!\n\n"
                    "🌌 Eu sou um assistente astronômico especializado.\n"
                    "📡 Use `SFajuda` para ver todos os comandos.",
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Explorando o universo")
    await ctx.send(embed=embed)
    speak("Olá! Eu sou o AstroBot.", user_id)

@bot.command()
async def valeu(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "valeu")
    atualizar_reputacao(user_id, 1)

    embed = discord.Embed(
        title=f"🛸 De nada, fico feliz em ajudar você, {ctx.author.mention}!",
        description=f"👋 Sempre que precisar, eu estarei aqui para ajudar você com o que conseguir.",
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Explorando o universo")
    await ctx.send(embed=embed)
    speak(f"De nada, {ctx.author.name}! Estou aqui para ajudar.", user_id)

@bot.command()
async def ajuda(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "ajuda")
    
    embed = discord.Embed(
        title="🪐 ASTROBOT - COMANDOS",
        description="═════════════════════════════════",
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name="📌 Básicos",
        value="`SFoi` → Cumprimentar\n`SFvaleu` → Agradecer\n`SFajuda` → Este menu",
        inline=False
    )
    
    embed.add_field(
        name="🛸 Exploração",
        value="`SFapod` → Imagem do dia (NASA)\n`SFiss` → Localização da ISS\n`SFconhecimento [tema]` → Buscar informações\n`SFlista` → Listar temas",
        inline=False
    )
    
    embed.add_field(
        name="🌌 Fatos",
        value="`SFspacefact` → Fato interativo\n`SFcuriosidade` → Curiosidade aleatória",
        inline=False
    )
    
    embed.add_field(
        name="📡 Tecnologia",
        value="`SFconfig` → Configurar voz\n`SFestatisticas` → Suas estatísticas\n`SFfeedback` → Enviar feedback",
        inline=False
    )
    
    embed.set_footer(text="AstroBot • Explore o universo!")
    await ctx.send(embed=embed)
    speak("Estes são os comandos disponíveis.", user_id)

@bot.command()
async def apod(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "apod")
    atualizar_reputacao(user_id, 2)
    
    await ctx.send("🛸 Buscando imagem astronômica do dia...")
    dados = get_apod()
    if dados is None:
        await ctx.send("❌ Erro ao buscar imagem da NASA.")
        return
    
    embed = discord.Embed(
        title=f"🌌 {dados['titulo']}",
        description=f"📅 {dados['data']}\n\n{dados['explicacao'][:500]}...",
        color=discord.Color.purple()
    )
    embed.set_image(url=dados['imagem'])
    embed.set_footer(text="Fonte: NASA • AstroBot")
    await ctx.send(embed=embed)
    speak(f"Imagem do dia: {dados['titulo']}", user_id)

@bot.command()
async def iss(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "iss")
    atualizar_reputacao(user_id, 2)
    
    await ctx.send("📡 Buscando localização da ISS...")
    dados = get_iss_location()
    if dados is None:
        await ctx.send("❌ Não foi possível obter a localização.")
        return
    
    embed = discord.Embed(
        title="🛰️ Estação Espacial Internacional",
        description=f"🌍 **Localização:**\nLatitude: `{dados['latitude']}`\nLongitude: `{dados['longitude']}`\n\n[Ver no Google Maps](https://www.google.com/maps?q={dados['latitude']},{dados['longitude']})",
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Acompanhando a ISS")
    await ctx.send(embed=embed)
    speak(f"A ISS está em latitude {dados['latitude']}", user_id)

@bot.command()
async def conhecimento(ctx, *, tema: str = None):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "conhecimento")
    atualizar_reputacao(user_id, 3)
    
    if tema is None:
        embed = discord.Embed(
            title="📖 Buscar Conhecimento",
            description="Use `SFconhecimento [tema]`\nEx: `SFconhecimento marte`\n\nUse `SFlista` para ver todos os temas.",
            color=discord.Color.purple()
        )
        await ctx.send(embed=embed)
        return
    
    tema = tema.lower().strip()
    
    for categoria, itens in CONHECIMENTO_ASTRONOMICO.items():
        for chave, valor in itens.items():
            if tema in chave or tema in valor.lower():
                embed = discord.Embed(
                    title=f"🌌 {chave.title()}",
                    description=valor,
                    color=discord.Color.purple()
                )
                embed.set_footer(text=f"AstroBot • {categoria.replace('_', ' ').title()}")
                await ctx.send(embed=embed)
                speak(valor[:200], user_id)
                return
    
    embed = discord.Embed(
        title="🔍 Tema não encontrado",
        description=f"Não encontrei `{tema}`.\nUse `SFlista` para ver todos os temas.",
        color=discord.Color.red()
    )
    await ctx.send(embed=embed)

@bot.command()
async def lista(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "lista")
    
    temas = []
    for categoria, itens in CONHECIMENTO_ASTRONOMICO.items():
        for chave in itens.keys():
            temas.append(f"• {chave.title()}")
    
    embed = discord.Embed(
        title="📋 Temas Disponíveis",
        description="\n".join(temas[:25]),
        color=discord.Color.purple()
    )
    embed.set_footer(text=f"Total: {len(temas)} temas • AstroBot")
    await ctx.send(embed=embed)

@bot.command()
async def spacefact(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "spacefact")
    atualizar_reputacao(user_id, 2)
    
    await ctx.send(
        "🔭 **Sobre o que você quer saber?**\n"
        "Digite: `estrelas`, `galaxias`, `planetas`, `luas`, "
        "`buracos_negros`, `missoes`, `fenomenos` ou `universo`"
    )
    speak("Sobre o que você quer saber?", user_id)
    
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel
    
    try:
        resposta = await bot.wait_for('message', timeout=60.0, check=check)
        pergunta = resposta.content.lower().strip()
        
        fatos_filtrados = [f for f in FATOS_ASTRONOMIA_EXPANDIDOS if pergunta in f["palavra"]]
        
        if fatos_filtrados:
            fato = random.choice(fatos_filtrados)
            embed = discord.Embed(
                title="💫 Fato Astronômico",
                description=fato["fato"],
                color=discord.Color.purple()
            )
            embed.set_footer(text="AstroBot • Curiosidade do espaço")
            await ctx.send(embed=embed)
            speak(fato["fato"], user_id)
        else:
            fato = random.choice(FATOS_ASTRONOMIA_EXPANDIDOS)
            embed = discord.Embed(
                title="💫 Fato Astronômico Aleatório",
                description=fato["fato"],
                color=discord.Color.purple()
            )
            await ctx.send(embed=embed)
            speak(fato["fato"], user_id)
            
    except:
        await ctx.send("⏰ Tempo esgotado! Use `SFspacefact` novamente.")

@bot.command()
async def curiosidade(ctx):
    user_id = str(ctx.author.id)
    atualizar_historico(user_id, "curiosidade")
    atualizar_reputacao(user_id, 1)
    
    fato = random.choice(FATOS_ASTRONOMIA_EXPANDIDOS)
    embed = discord.Embed(
        title="🌟 Curiosidade Astronômica",
        description=fato["fato"],
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Curiosidade do dia")
    await ctx.send(embed=embed)
    speak(fato["fato"], user_id)

@bot.command()
async def estatisticas(ctx):
    user_id = str(ctx.author.id)
    historico = carregar_json(ARQUIVO_HISTORICO)
    reputacao = carregar_json(ARQUIVO_REPUTACAO)
    
    dados = historico.get(user_id, {"comandos": {}, "total": 0})
    pontos = reputacao.get(user_id, 0)
    
    if dados["total"] == 0:
        embed = discord.Embed(
            title="📊 Suas Estatísticas",
            description="Você ainda não usou nenhum comando! 🚀",
            color=discord.Color.purple()
        )
        await ctx.send(embed=embed)
        return
    
    comandos_ordenados = sorted(dados["comandos"].items(), key=lambda x: x[1], reverse=True)
    top_comandos = "\n".join([f"• `{cmd}`: {qtd} vezes" for cmd, qtd in comandos_ordenados[:5]])
    
    embed = discord.Embed(
        title="📊 Suas Estatísticas",
        description=f"**👤 Usuário:** {ctx.author.mention}\n"
                    f"**📝 Total de comandos:** {dados['total']}\n"
                    f"**⭐ Reputação:** {pontos} pontos\n\n"
                    f"**🏆 Top comandos:**\n{top_comandos}",
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Continue explorando!")
    await ctx.send(embed=embed)

# ==========================================
# 📝 COMANDO FEEDBACK
# ==========================================

@bot.command()
async def feedback(ctx, *, mensagem: str = None):
    """Envia feedback para melhorar o bot."""
    
    if mensagem is None:
        embed = discord.Embed(
            title="❓ Como usar o SFfeedback",
            description="📝 **Digite:** `SFfeedback [sua mensagem]`\n\n"
                        "**Exemplos:**\n"
                        "• `SFfeedback O bot está incrível! 🚀`\n"
                        "• `SFfeedback Adorei a imagem do dia!`\n"
                        "• `SFfeedback Poderiam adicionar mais planetas!`\n\n"
                        "💡 Seu feedback é muito importante para melhorarmos o AstroBot!",
            color=discord.Color.blue()
        )
        embed.set_footer(text="AstroBot • Sua opinião importa!")
        await ctx.send(embed=embed)
        return
    
    user_id = str(ctx.author.id)
    salvar_feedback(user_id, mensagem)
    atualizar_historico(user_id, "feedback")
    atualizar_reputacao(user_id, 5)
    
    embed = discord.Embed(
        title="✅ Feedback Enviado!",
        description=f"📝 Sua mensagem foi registrada com sucesso!\n\n*\"{mensagem}\"*\n\n🌟 Obrigado por ajudar a melhorar o AstroBot!",
        color=discord.Color.purple()
    )
    embed.set_footer(text="AstroBot • Sempre evoluindo!")
    await ctx.send(embed=embed)
    speak("Obrigado pelo seu feedback!", user_id)

# ==========================================
# 🔄 TRATAMENTO DE ERROS (CORRIGIDO)
# ==========================================

@bot.event
async def on_command_error(ctx, error):
    """Trata erros de comando de forma amigável."""
    
    print(f"🔥 ERRO REAL: {error}")
    
    if isinstance(error, commands.CommandNotFound):
        embed = discord.Embed(
            title="❌ Comando não encontrado",
            description=f"O comando `{ctx.invoked_with}` não existe.\n\nUse `SFajuda` para ver todos os comandos disponíveis.",
            color=discord.Color.red()
        )
        await ctx.send(embed=embed)
        return
    
    if isinstance(error, commands.MissingRequiredArgument):
        embed = discord.Embed(
            title="❌ Faltou informação!",
            description=f"O comando `{ctx.invoked_with}` precisa de mais informações.\n\nUse `SFajuda` para ver como usar corretamente.",
            color=discord.Color.red()
        )
        await ctx.send(embed=embed)
        return
    
    embed = discord.Embed(
        title="❌ Ocorreu um erro inesperado",
        description="Tente novamente mais tarde. Se o erro persistir, use `SFfeedback` para reportar.",
        color=discord.Color.red()
    )
    await ctx.send(embed=embed)
    print(f"❌ Erro completo: {error}")

# ==========================================
# 🚀 EVENTOS DE AUTOMAÇÃO
# ==========================================

@bot.event
async def on_ready():
    """Executa quando o bot está pronto."""
    print(f"🚀 AstroBot está online!")
    print(f"📡 Conectado como {bot.user.name}")
    print(f"🆔 ID: {bot.user.id}")
    print(f"🌌 Servindo em {len(bot.guilds)} servidor(es)")
    print("=" * 50)
    print("Comandos disponíveis:")
    print("  SFoi, SFvaleu, SFajuda, SFapod, SFiss, SFconhecimento, SFlista")
    print("  SFspacefact, SFcuriosidade, SFconfig, SFestatisticas, SFfeedback")
    print("=" * 50)
    
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="🌌 o universo | SFajuda"
        )
    )

@bot.event
async def on_member_join(member):
    """Mensagem automática quando um novo membro entra."""
    canal_sistema = discord.utils.get(member.guild.text_channels, name="bem-vindo")
    if canal_sistema:
        embed = discord.Embed(
            title="🛸 Bem-vindo ao Espaço!",
            description=f"Olá {member.mention}! 🌌\n\nAqui você pode explorar o universo com o **AstroBot**!\n\nDigite `SFajuda` para ver todos os comandos.",
            color=discord.Color.purple()
        )
        embed.set_footer(text="AstroBot • Explorando o cosmos!")
        await canal_sistema.send(embed=embed)

# ==========================================
# 🚀 INICIA O BOT
# ==========================================

bot.run("")
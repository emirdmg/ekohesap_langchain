def fetch_mcp_tools():
    """
    Ekohesap MCP sunucusuna bağlanarak kullanılabilir tüm araçları (tools) dinamik olarak çeker.
    """
    mcp_url = config.EKOHESAP_MCP_URL
    bearer_token = config.EKOHESAP_BEARER_TOKEN
    if not mcp_url or not bearer_token:
        print("⚠️ Uyarı: MCP URL veya Bearer Token eksik!")
        return []

    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list"
    }

    try:
        print("🔄 Ekohesap MCP sunucusundan araçlar yükleniyor...")
        response = requests.post(mcp_url, headers=headers, json=payload, timeout=10)
        
        if response.status_code != 200:
            print(f"[KRİTİK HATA] MCP Sunucusu reddetti! Kod: {response.status_code}, Detay: {response.text}")
            return []

        response_json = response.json()
        raw_tools = response_json.get("result", {}).get("tools", [])

        # OpenAI ve LangChain'in anlayacağı standart formata (Function Calling formatına) dönüştürüyoruz
        formatted_tools = []
        for t in raw_tools:
            formatted_tools.append({
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t["description"],
                    "parameters": t["inputSchema"]
                }
            })

        print(f"✅ Başarılı! Ekohesap'tan {len(formatted_tools)} adet araç yüklendi.")
        
        # Geliştirme aşamasında inceleyebilmek için yerel bir JSON dosyasına da kaydedelim
        with open("ekohesap_tools_listesi.json", "w", encoding="utf-8") as f:
            json.dump(formatted_tools, f, ensure_ascii=False, indent=4)

        return formatted_tools

    except Exception as e:
        print(f"[KRİTİK HATA] MCP araçları çekilirken bir hata oluştu: {str(e)}")
        return []

# Modül import edildiğinde araçları hafızaya yükle
GLOBAL_TOOLS = fetch_mcp_tools()
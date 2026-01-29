import requests
import pandas as pd

class TVDBClient:
    BASE_URL = "https://api4.thetvdb.com/v4"

    def __init__(self, token):
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def _get(self, endpoint, params=None):
        url = f"{self.BASE_URL}{endpoint}"
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code != 200:
            raise Exception(f"Error {response.status_code}: {response.text}")
        
        return response.json()

    def buscar_series_name(self, query):
        """
        Busca series por nombre.
        Endpoint: /search/series
        """
        
        params = {"query": query, "type": "series"} 
        data = self._get("/search", params=params)
        
        if "data" in data:
            return data["data"]
        return []
    
    

if __name__ == "__main__":
    MI_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJhZ2UiOiIiLCJhcGlrZXkiOiI0MGNjYjFiMC1iNjExLTQxMGEtODFmMy03OTQ2M2MyY2MxMDkiLCJjb21tdW5pdHlfc3VwcG9ydGVkIjpmYWxzZSwiZXhwIjoxNzcxNjE2NTA2LCJnZW5kZXIiOiIiLCJoaXRzX3Blcl9kYXkiOjEwMDAwMDAwMCwiaGl0c19wZXJfbW9udGgiOjEwMDAwMDAwMCwiaWQiOiIyOTMxMDkzIiwiaXNfbW9kIjpmYWxzZSwiaXNfc3lzdGVtX2tleSI6ZmFsc2UsImlzX3RydXN0ZWQiOmZhbHNlLCJwaW4iOm51bGwsInJvbGVzIjpbXSwidGVuYW50IjoidHZkYiIsInV1aWQiOiIifQ.bP7t2rg-9e8JSMiRdE6cnwBn-I5SFpb1z3-Z6ha-fBnUQCwCUS50BWpZoViLsABWgS1OpP0uCcvJclQLIA9hvgnc5Tyyt0xOOSO53O2TVw9hSflg7emFBkGq7iBvyavKv4LoZk320ZLSfLdjcohJevdXc6H1nbXA8KxejDuitMWnbbORzJiR4d4U_BbNbhQHq5qnoowDPLThuWYFgQPD_MErFYju8RNHqRN4wMQheD34i0NX3abhnlVbAMw0Eapv5V2UH6uFkUxpHvpiY7dRe46-R1FzYNEyW1c3_u4Kxud17E-FHoAhGV7BsYxrrZ05bpXwTXh9rxAZl7Mg3zFQ3q9ApT2RuVH79UH_QmdYhaYfKcVjw6wGc8amP1rNCRSpJ4U2ApOJeX0VX6a09XhaRzQ0Nfjcusm1GhXkQyg1VYxFqakZCglrMQh7RxEWAK8PA24VpB_BQrlKO9mHxo2Q2lpSHFK7wQjuFjKFJkwKXVRMa5OF96MLu420nXvIg1oNvsQgQ_1xtaI1pt7zr5EKdw9KE0CmRL88URZuoPktmuEGxLgpeMIFrkuqqPU_x9or7BOTi6ts6RJsQtIi5AMAFcJJ62vC-DEiP-9jaisJeyh35q-zEZioSe1WhAYQBpaJgMZmVup641bqLt2InoixdRSEYssfHM0OVPXiO19KYjo"

    try:
        client = TVDBClient(MI_TOKEN)

        # -- PUNTO 1 --
        print("--- 1. BUSCANDO SERIES DE DRAGON BALL ---")
        resultados = client.buscar_series_name("Dragon Ball")
        
        df_series = pd.DataFrame(resultados)
        
    
        cantidad_total = len(resultados)
        
        print(f"Total de registros encontrados: {cantidad_total}")
        
        if not df_series.empty:
            cols_to_show = ['name', 'year', 'id'] 
            cols_existentes = [c for c in cols_to_show if c in df_series.columns]
            print(df_series[cols_existentes].head(10))

        # --- PUNTO 2 ---
        print("\n--- 2. BUSCANDO LA SERIE DE 1986 ---")
        
        df_series['year_num'] = pd.to_numeric(df_series['year'], errors='coerce')
        
        df_ordenado = df_series.sort_values(by='year_num', ascending=True)
        
        
        mas_antigua = df_ordenado.iloc[0]
        
        id_serie = mas_antigua['id']
        poster_url = mas_antigua.get('image_url') 
        
        print(f"✅ La serie más antigua es: {mas_antigua['name']} ({mas_antigua['year']})")
        print(f"🆔 ID: {id_serie}")
        print(f"🖼️ URL del Poster: {poster_url}")


    except Exception as e:
        print(f"Ha ocurrido un error: {e}")

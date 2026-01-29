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
    
    def get_all_episodes(self, series_id, lang="spa"):
        """
        Descarga todos los episodios de la serie dada su ID.
        """
        all_episodes = []
        page = 0
        endpoint = f"/series/{series_id}/episodes/official"
        
        while True:
            try:
                params = {"page": page, "lang": lang}
                data = self._get(endpoint, params=params)
                
                if "data" in data and "episodes" in data["data"]:
                    batch = data["data"]["episodes"]
                    if not batch: 
                        break

                    all_episodes.extend(batch)
                    print(f"   -> Página {page} descargada ({len(batch)} episodios)")
                    page += 1
                else:
                    break 
            except Exception as e:
                print(f"Aviso en página {page}: {e}")
                break
                
        return all_episodes
    
    def buscar_movie(self, query):
        """
        Busca películas por nombre.
        Endpoint: /search
        """
        params = {"query": query, "type": "movie"} 
        data = self._get("/search", params=params)
        
        if "data" in data:
            return data["data"]
        return []

    def get_movie_extended(self, movie_id):
        """
        Obtiene TODA la información de la película (incluyendo personajes).
        Endpoint: /movies/{id}/extended
        Estrategia: Usamos 'extended' porque es más robusto que '/characters'.
        """
        endpoint = f"/movies/{movie_id}/extended"

        data = self._get(endpoint)
        
        if "data" in data:
            return data["data"]
        return {}
        
    def get_people(self, people_id):
        """
        Obtiene información de la persona (actor).
        Endpoint: /people/{id}
        """
        endpoint = f"/people/{people_id}"
        data = self._get(endpoint)
        
        if "data" in data:
            return data["data"]
        return {}
    
    def get_people_extended(self, people_id):
        """
        Obtiene TODA la información de la persona (actor).
        Endpoint: /people/{id}/extended
        """
        endpoint = f"/people/{people_id}/extended"
        data = self._get(endpoint)
        
        if "data" in data:
            return data["data"]
        return {}
    
    def mejor_pelicula_anio_usa(self, year):
        """
        1. Busca películas de USA de un año.
        2. Saca sus IDs.
        3. Pide el score de cada una.
        4. Devuelve la ganadora.
        """
        print(f"--- BUSCANDO LA MEJOR PELÍCULA DE USA ({year}) ---")
        
        params = {
            "query": "a", 
            "type": "movie", 
            "year": year, 
            "country": "usa",
            "page": 0 
        }
        
        data = self._get("/search", params=params)
        candidates = []

        if "data" in data and data["data"]:
            df = pd.DataFrame(data["data"])
            
            best_movie = None
            max_score = -1

            for index, row in df.iterrows():
                try:
                    movie_id = row['id'].split("-")[-1] 
                    details = self.get_movie_extended(movie_id) 
                    
                    score = details.get('score', 0)
                    
                    if score > max_score:
                        max_score = score
                        best_movie = details
                        
                except Exception:
                    continue 

            # PASO 3: Resultado final
            if best_movie:
                return best_movie
            
        print("No se encontraron películas.")
        return None

    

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
            print(df_series[cols_existentes].head(cantidad_total))

        # --- PUNTO 2 ---
        print("\n--- 2. SERIIE DE 1986 ---")
        
        df_series['year_num'] = pd.to_numeric(df_series['year'], errors='coerce')
        df_ordenado = df_series.sort_values(by='year_num', ascending=True)
        
        mas_antigua = df_ordenado.iloc[0]
        
        # --- CORRECCIÓN AQUÍ: Limpieza del ID ---
        raw_id = mas_antigua['id'] 
        
        if isinstance(raw_id, str) and "-" in raw_id:
            id_serie = raw_id.split("-")[-1] 
        else:
            id_serie = raw_id
            
        poster_url = mas_antigua.get('image_url') 
        
        print(f"La serie más antigua es: {mas_antigua['name']} ({mas_antigua['year']})")
        print(f"ID ORIGINAL: {raw_id} -> ID LIMPIO: {id_serie}")
        print(f"URL: {poster_url}")

        # --- PUNTO 3 ---
        print("\n--- 3. PRIMER EPISODIO DE LA TERCERA TEMPORADA ---")
        
        if id_serie:
            episodios = client.get_all_episodes(id_serie, lang="spa")
            
            if episodios:
                df = pd.DataFrame(episodios)
                
                df['seasonNumber'] = pd.to_numeric(df['seasonNumber'], errors='coerce')
                df['number'] = pd.to_numeric(df['number'], errors='coerce')
                
                filtro = (df['seasonNumber'] == 3) & (df['number'] == 1)
                resultado = df[filtro]
                
                if not resultado.empty:
                    ep = resultado.iloc[0]
                    print(f"Nombre: {ep.get('name')}")
                    print(f"Fecha: {ep.get('aired')}")
                    print(f"Descripción: {ep.get('overview')}")
                else:
                    print("No se encontró la Temporada 3, Episodio 1")
            else:
                print("No se descargaron episodios")
        else:
            print("Id no válido")

        # --- PUNTO 4 ---
        print("\n--- 4. ACTOR DE GOKU EN DRAGONBALL EVOLUTION (2009) ---")
        
        query_peli = "Dragonball Evolution"
        resultados_peli = client.buscar_movie(query_peli)
        
        df_peli = pd.DataFrame(resultados_peli)
        
        df_peli['year'] = pd.to_numeric(df_peli['year'], errors='coerce')
        peli_2009 = df_peli[df_peli['year'] == 2009]
            
        la_peli = peli_2009.iloc[0]
        
        # --- LIMPIEZA DE ID ---
        raw_id = la_peli['id'] 
        if isinstance(raw_id, str) and "-" in raw_id:
            id_peli = raw_id.split("-")[-1] 
        else:
            id_peli = raw_id
        
        print(f"Película encontrada: {la_peli['name']} (ID: {id_peli})")
        
        movie_data = client.get_movie_extended(id_peli)
        
        personajes = movie_data.get('characters', [])
        
        df_personajes = pd.DataFrame(personajes)
        
        filtro_goku = df_personajes['name'].str.contains("Goku", case=False, na=False)
        goku_row = df_personajes[filtro_goku]
            
        actor_data = goku_row.iloc[0]
        id_actor = actor_data.get('peopleId')
        
        datos_actor = client.get_people_extended(id_actor)
        nombre_actor = datos_actor.get('name')
        peliculas_actor = datos_actor.get('characters', [])

        print(f"Actor que interpretó a Goku: {nombre_actor} . Películas/Series del actor: {len(peliculas_actor)}")
        
        # datos para el punto 5
        df_peliculas_actor = pd.DataFrame(peliculas_actor)

        df_peliculas = df_peliculas_actor.dropna(subset=['movie']).copy()
        df_peliculas['titulo'] = df_peliculas['movie'].apply(lambda x: x.get('name'))
        df_peliculas['anio'] = df_peliculas['movie'].apply(lambda x: x.get('year'))

        print(df_peliculas[['titulo', 'anio']].head(peliculas_actor.__len__()))

        # --- PUNTO 5: MEJOR PELÍCULA USA DEL AÑO DE "LA GUERRA DE LOS MUNDOS" ---
        print("\n--- 5. LA MEJOR VALORADA DE USA ---")
    
        winner = client.mejor_pelicula_anio_usa(2005)

        if winner:
            print(f"ítulo: {winner.get('name')}")
        else:
            print("No se encontró la mejor película.")

    except Exception as e:
        print(f"Ha ocurrido un error: {e}")

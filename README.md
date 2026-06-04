# JS-chatbot

Ovaj repozitorij sadrži kod za RAG (Retrieval-Augmented Generation) chatbot specijaliziran za odgovaranje na pitanja o JavaScript dokumentaciji. 

Projekt je izrađen u sklopu stručne prakse u tvrtki AlphaWave d.o.o. Chatbot nema grafičko sučelje, već se u potpunosti pokreće i koristi unutar terminala. Svi podaci i jezični modeli vrte se isključivo lokalno, što osigurava potpunu privatnost.

## Tehnologije
* **Python** (glavni programski jezik)
* **BeautifulSoup4 & Requests** (za web scraping MDN dokumentacije)
* **ChromaDB** (za lokalnu vektorsku bazu podataka)
* **Ollama** (za lokalno pokretanje LLM-a)
* **Jupyter Notebook** (za scraping)

## Struktura projekta
* `scraping.ipynb` - Jupyter bilježnica zadužena za dohvaćanje, čišćenje i spremanje JS dokumentacije s weba u PDF format.
* `build_db.py` - Python skripta koja učitava PDF datoteke, siječe tekst na isječke (chunks), pretvara ih u vektore pomoću Ollame i sprema u ChromaDB.
* `chatbot.py` - Glavna skripta koja pokreće interaktivni terminal u kojem korisnik postavlja pitanja.
* `pdfs/` - Direktorij u koji se spremaju prikupljeni PDF dokumenti (generira se nakon scrapinga).
* `chroma_db/` - Direktorij u koji se sprema Chroma vektorska baza (generira se pokretanjem `build_db.py`).

## Preduvjeti 
Prije pokretanja projekta, pobrinite se da imate instalirano sljedeće:
1. **Python 3.9** ili noviji.
2. **Ollama**: Preuzmite i instalirajte alat s [Ollama službene stranice](https://ollama.com/).
3. Preuzmite jezični model `phi3:mini` (odabran zbog manjih hardverskih zahtjeva). Otvorite terminal i upišite:
   ```bash
   ollama run phi3:mini

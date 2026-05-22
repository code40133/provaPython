import sys
import shlex

# =====================================================================
# 1. I TOKEN (La materia prima)
# =====================================================================
class Token:
    def __init__(self, tipo, valore, riga):
        self.tipo = tipo      # Es: 'KEYWORD', 'NUMBER', 'STRING', 'NEWLINE'
        self.valore = valore  # Es: 'MOSTRA', 5, 'Ciao'
        self.riga = riga      # Utile per segnalare gli errori nel punto giusto

    def __repr__(self):
        return f"Token({self.tipo}, {repr(self.valore)}, R:{self.riga})"

# =====================================================================
# 2. IL LEXER (Il frullatore)
# =====================================================================
def analizzatore_lessicale(codice_testo):
    """Prende il testo grezzo e lo trasforma in una lista piatta di Token."""
    elenco_token = []
    
    for num_riga, linea in enumerate(codice_testo.splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue # Salta righe vuote e commenti
            
        try:
            parole = shlex.split(linea)
        except ValueError:
            print(f"Errore Lessicale alla riga {num_riga}: Virgolette aperte e mai chiuse.")
            sys.exit(1)
            
        for parola in parole:
            if parola in ("MOSTRA", "RIPETI"):
                elenco_token.append(Token("KEYWORD", parola, num_riga))
            elif parola.isdigit():
                elenco_token.append(Token("NUMBER", int(parola), num_riga))
            else:
                elenco_token.append(Token("STRING", parola, num_riga))
                
        # Alla fine di ogni riga logica, inseriamo un token di sosta
        elenco_token.append(Token("NEWLINE", "\n", num_riga))
        
    return elenco_token

# =====================================================================
# 3. L'A.S.T. (L'Albero Sintattico Astratto)
# =====================================================================
# Definiamo i "nodi" che formeranno la struttura del nostro albero in memoria

class NodoAST: pass

class NodoProgramma(NodoAST):
    """Il nodo radice di tutto l'albero. Contiene una lista di comandi."""
    def __init__(self, istruzioni):
        self.istruzioni = istruzioni

class NodoMostra(NodoAST):
    """Nodo che rappresenta l'azione di stampare."""
    def __init__(self, testo, riga):
        self.testo = testo
        self.riga = riga

class NodoRipeti(NodoAST):
    """Nodo che rappresenta il ciclo."""
    def __init__(self, volte, testo, riga):
        self.volte = volte
        self.testo = testo
        self.riga = riga

# =====================================================================
# 4. IL PARSER (L'Ingegnere Edile)
# =====================================================================
class Parser:
    """Prende i token piatti e costruisce l'albero geometrico (AST)."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.posizione = 0

    def ottieni_corrente(self):
        if self.posizione < len(self.tokens):
            return self.tokens[self.posizione]
        return None

    def consuma(self, tipo_atteso):
        """Verifica il token corrente: se è del tipo giusto va avanti, altrimenti si blocca."""
        tok = self.ottieni_corrente()
        if not tok:
            print(f"Errore Sintattico: Fine del file inaspettata. Atteso {tipo_atteso}")
            sys.exit(1)
        if tok.tipo != tipo_atteso:
            print(f"Errore Sintattico alla riga {tok.riga}: Atteso {tipo_atteso}, trovato invece '{tok.valore}' ({tok.tipo})")
            sys.exit(1)
        self.posizione += 1
        return tok

    def analizza(self):
        istruzioni = []
        while self.ottieni_corrente() is not None:
            # Pulisce eventuali NEWLINE in eccesso
            if self.ottieni_corrente().tipo == "NEWLINE":
                self.posizione += 1
                continue
            istruzioni.append(self.parse_comando())
        return NodoProgramma(istruzioni)

    def parse_comando(self):
        tok_chiave = self.consuma("KEYWORD")
        
        if tok_chiave.valore == "MOSTRA":
            tok_testo = self.consuma("STRING")
            self.consuma("NEWLINE") # Il comando deve finire andando a capo
            return NodoMostra(tok_testo.valore, tok_chiave.riga)
            
        elif tok_chiave.valore == "RIPETI":
            tok_volte = self.consuma("NUMBER")
            tok_testo = self.consuma("STRING")
            self.consuma("NEWLINE")
            return NodoRipeti(tok_volte.valore, tok_testo.valore, tok_chiave.riga)

# =====================================================================
# 5. L'INTERPRETE (L'Esecutore)
# =====================================================================
class Interprete:
    """Non sa nulla di testo o token. Riceve l'AST e lo esegue camminando sui nodi."""
    def esegui(self, nodo):
        # Questo trucco devia la chiamata alla funzione corretta in base al tipo di nodo
        nome_metodo = f"visita_{type(nodo).__name__}"
        metodo = getattr(self, nome_metodo)
        return metodo(nodo)

    def visita_NodoProgramma(self, nodo):
        for istruzione in nodo.istruzioni:
            self.esegui(istruzione)

    def visita_NodoMostra(self, nodo):
        print(nodo.text_to_print if hasattr(nodo, 'text_to_print') else nodo.testo)

    def visita_NodoRipeti(self, nodo):
        for _ in range(nodo.volte):
            print(nodo.testo)

# =====================================================================
# AVVIAMENTO DEL MOTORE
# =====================================================================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python motore_professionale.py [file.pippo]")
        sys.exit(1)
        
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        codice_sorgente = f.read()

    # Fase 1: Lexing (Testo -> Token)
    lista_token = analizzatore_lessicale(codice_sorgente)
    
    # Fase 2: Parsing (Token -> Albero AST)
    parser = Parser(lista_token)
    albero_ast = parser.analizza()
    
    # Fase 3: Execution (Albero AST -> Risultato)
    interprete = Interprete()
    interprete.esegui(albero_ast)
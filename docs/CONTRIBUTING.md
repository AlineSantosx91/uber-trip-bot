# 🤝 Guia de Contribuição

Este documento explica como contribuir mantendo os padrões de qualidade Orla Code Standards.

## 📋 Antes de Adicionar Código

### Checklist de Validação

Antes de adicionar qualquer funcionalidade, pergunte-se:

1. **YAGNI - Você realmente precisa disso?**
   - [ ] Há uma demanda real e clara?
   - [ ] Não é apenas "pode ser útil no futuro"?
   - [ ] Resolve um problema atual?

2. **KISS - A solução é simples?**
   - [ ] É a forma mais direta de resolver?
   - [ ] Evita abstrações desnecessárias?
   - [ ] Será fácil para outros entenderem?

3. **DRY - É duplicação real?**
   - [ ] O código duplicado representa o mesmo conhecimento?
   - [ ] A abstração será mais clara que a duplicação?
   - [ ] Não é apenas código similar com propósitos diferentes?

4. **SOLID - Responsabilidade única?**
   - [ ] A função/módulo tem apenas uma responsabilidade?
   - [ ] O nome deixa clara essa responsabilidade?

## 🏗️ Adicionando Novas Funcionalidades

### Exemplo: Adicionar Novo Tipo de Agregação

**Demanda:** "Quero saber qual é o destino mais frequente"

**Implementação seguindo os princípios:**

1. **Atualizar `query_interpreter.py`:**
```python
# Adicionar novo tipo no prompt
def criar_prompt_interpretacao(pergunta: str) -> str:
    return f"""
    # ...
    "tipo_agregacao": "count" | "sum" | "average" | "most_frequent",
    # ...
    """

# Atualizar validação
def validar_query(query: Dict[str, Any]) -> Dict[str, Any]:
    tipos_validos = ["count", "sum", "average", "most_frequent"]
    # ...
```

2. **Atualizar `analytics_engine.py`:**
```python
def aplicar_agregacao(df: pd.DataFrame, tipo_agregacao: str) -> Any:
    # ...
    elif tipo_agregacao == "most_frequent":
        # Retorna o destino mais frequente
        return df["destino"].mode()[0] if len(df) > 0 else None
```

3. **Atualizar `analytics_engine.py` - formatação:**
```python
def formatar_resposta(resultado: Any, query: Dict[str, Any]) -> str:
    # ...
    elif tipo == "most_frequent":
        resposta = f"O destino mais frequente é '{resultado}'"
```

**Por que esta implementação segue os princípios:**
- ✅ Simplicidade: código direto, sem abstrações
- ✅ YAGNI: adiciona apenas o necessário
- ✅ Responsabilidade única: cada módulo cuida de sua parte
- ✅ DRY: reutiliza estrutura existente

---

### Exemplo: Adicionar Novo Formato de Dados

**Demanda:** "Quero carregar dados de um arquivo Excel"

**Implementação seguindo os princípios:**

1. **Atualizar `requirements.txt`:**
```
openpyxl==3.1.2
```

2. **Atualizar `data_loader.py`:**
```python
def carregar_dados_uber(caminho_arquivo: str) -> pd.DataFrame:
    arquivo = Path(caminho_arquivo)
    
    if not arquivo.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")
    
    if arquivo.suffix == ".csv":
        df = pd.read_csv(caminho_arquivo)
    elif arquivo.suffix == ".json":
        df = pd.read_json(caminho_arquivo)
    elif arquivo.suffix in [".xlsx", ".xls"]:
        df = pd.read_excel(caminho_arquivo)
    else:
        raise ValueError(f"Formato não suportado: {arquivo.suffix}")
    
    return normalizar_dados(df)
```

**Por que esta implementação segue os princípios:**
- ✅ Simplicidade: apenas adiciona uma condição
- ✅ Responsabilidade única: mantém no módulo correto
- ✅ Sem overengineering: não cria factory pattern desnecessário

---

## ❌ O Que Evitar

### Anti-padrão 1: Overengineering

**❌ Ruim:**
```python
class DataLoaderFactory:
    @staticmethod
    def create_loader(file_type: str) -> AbstractDataLoader:
        if file_type == "csv":
            return CSVDataLoader()
        elif file_type == "json":
            return JSONDataLoader()
        # ...

class AbstractDataLoader(ABC):
    @abstractmethod
    def load(self, path: str) -> pd.DataFrame:
        pass

class CSVDataLoader(AbstractDataLoader):
    def load(self, path: str) -> pd.DataFrame:
        return pd.read_csv(path)
```

**✅ Bom:**
```python
def carregar_dados_uber(caminho_arquivo: str) -> pd.DataFrame:
    if arquivo.suffix == ".csv":
        return pd.read_csv(caminho_arquivo)
    elif arquivo.suffix == ".json":
        return pd.read_json(caminho_arquivo)
```

**Por quê?**
- Mais simples e direto
- Sem abstrações desnecessárias
- Mais fácil de entender e manter

---

### Anti-padrão 2: Funcionalidades Antecipadas

**❌ Ruim:**
```python
# Adicionar cache "por precaução"
class QueryCache:
    def __init__(self):
        self._cache = {}
    
    def get(self, key: str) -> Optional[Any]:
        return self._cache.get(key)
    
    def set(self, key: str, value: Any) -> None:
        self._cache[key] = value

# Sendo que não há evidência de que cache é necessário
```

**✅ Bom:**
- Não adicionar cache até que haja problema de performance real
- Medir primeiro, otimizar depois

---

### Anti-padrão 3: Abstração de Duplicação Trivial

**❌ Ruim:**
```python
def criar_mensagem_erro_arquivo(arquivo: str) -> str:
    return f"Arquivo não encontrado: {arquivo}"

def criar_mensagem_erro_campo(campo: str) -> str:
    return f"Campo obrigatório faltando: {campo}"

# Abstrações triviais não agregam valor
```

**✅ Bom:**
```python
raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")
raise ValueError(f"Campo obrigatório faltando: {campo}")

# Strings inline são claras e diretas
```

---

## 📝 Nomenclatura

### Funções
- Use verbos no infinitivo
- Seja descritivo
- Sem abreviações desnecessárias

**✅ Bom:**
```python
def carregar_dados_uber()
def aplicar_filtros()
def executar_query()
def formatar_resposta()
```

**❌ Ruim:**
```python
def load_data()  # Mistura inglês/português
def apply_f()    # Abreviação não clara
def process()    # Muito genérico
```

### Variáveis
- Use substantivos
- Seja descritivo
- Prefixe DataFrames com `df_`

**✅ Bom:**
```python
df_filtrado = aplicar_filtros(df, query)
resultado = aplicar_agregacao(df_filtrado, tipo)
resposta = formatar_resposta(resultado, query)
```

**❌ Ruim:**
```python
data = aplicar_filtros(df, query)  # Muito genérico
r = aplicar_agregacao(data, tipo)  # Abreviação
msg = formatar_resposta(r, query)  # Abreviação
```

---

## 💬 Comentários

### O Que Comentar

**✅ Comente o "por quê":**
```python
# O Uber pode exportar dados em formatos diferentes
# Esta normalização garante compatibilidade
def normalizar_dados(df: pd.DataFrame) -> pd.DataFrame:
    # ...
```

**✅ Comente decisões não óbvias:**
```python
# Temperature=0 para respostas determinísticas
resposta = client.chat.completions.create(
    model="gpt-3.5-turbo",
    temperature=0,
    # ...
)
```

### O Que NÃO Comentar

**❌ Não comente o óbvio:**
```python
# Lê o arquivo CSV
df = pd.read_csv(caminho_arquivo)

# Retorna o DataFrame
return df
```

**❌ Não use comentários como muleta para código ruim:**
```python
# Esta função faz X, Y e Z
def processar_tudo():  # Violação de responsabilidade única
    # ...
```

---

## 🧪 Testes (quando adicionar)

### Quando adicionar testes?

**Adicione testes quando:**
- A funcionalidade é crítica
- A lógica é complexa
- Há risco de regressão
- Há demanda real de testes

**Não adicione testes quando:**
- É código trivial (getters/setters)
- É apenas orquestração
- YAGNI - não há demanda real

### Padrão de Nomenclatura de Testes

**Seguindo Orla Standards - padrão BDD:**

```python
def test_dado_dados_validos_quando_carregar_entao_retorna_dataframe():
    # Arrange (Dado)
    caminho = "exemplo_dados.csv"
    
    # Act (Quando)
    df = carregar_dados_uber(caminho)
    
    # Assert (Então)
    assert len(df) > 0
    assert "data" in df.columns
    assert "valor" in df.columns
```

**Nome do teste = "Dado...Quando...Então"**

---

## 🔄 Refatoração

### Quando refatorar?

**Refatore quando:**
- O código fica difícil de entender
- Há duplicação real (não trivial)
- A responsabilidade fica confusa
- Há feedback claro de problemas

**Não refatore quando:**
- "Não gosto do estilo"
- "Poderia ser mais elegante"
- Antecipação de mudanças futuras
- Abstração por abstração

### Como refatorar?

1. Identifique o problema real
2. Escreva testes (se não houver)
3. Refatore incrementalmente
4. Valide que não quebrou nada
5. Não misture refatoração com features

---

## 📦 Dependências

### Adicionando novas dependências

**Pergunte-se:**
- [ ] É realmente necessária?
- [ ] Não existe solução na stdlib?
- [ ] É uma biblioteca madura e mantida?
- [ ] O custo-benefício vale a pena?

**✅ Justificativas válidas:**
- `pandas` - essencial para análise de dados
- `openai` - necessário para interpretação
- `python-dotenv` - padrão para variáveis de ambiente

**❌ Dependências desnecessárias:**
- Framework web para CLI
- ORM para dados em memória
- Biblioteca de logging complexa para uso pessoal

---

## 🎯 Commits

### Formato Conventional Commits

**Seguindo Orla Standards:**

```
type(context): #issue-number - mensagem descritiva
```

**Types:**
- `feat` - nova funcionalidade
- `fix` - correção de bug
- `refactor` - refatoração sem mudar comportamento
- `docs` - apenas documentação
- `test` - adicionar/modificar testes
- `chore` - tarefas de manutenção

**Exemplos:**
```bash
feat(analytics): #123 - adiciona agregação de destino mais frequente
fix(loader): #456 - corrige normalização de datas
refactor(query): #789 - simplifica lógica de validação
docs(readme): #101 - adiciona exemplos de uso
```

---

## ✅ Checklist Final

Antes de considerar uma contribuição completa:

- [ ] Segue princípios KISS, YAGNI, DRY
- [ ] Responsabilidade única clara
- [ ] Nomenclatura descritiva
- [ ] Comentários explicam "por quê", não "o quê"
- [ ] Sem código morto ou comentado
- [ ] Sem abstrações desnecessárias
- [ ] Sem funcionalidades antecipadas
- [ ] README atualizado se necessário
- [ ] Commit message no padrão Conventional Commits

---

## 🎓 Aprendizado Contínuo

**Lembre-se:**
- Código simples > Código "elegante"
- Clareza > Cleverness
- Manutenibilidade > Performance prematura
- Necessidade real > Antecipação

**Quando em dúvida:**
- Escolha a solução mais simples
- Não adicione o que não precisa agora
- Código pode ser refatorado depois
- Perfeito é inimigo do bom

---

## 📚 Referências

- [Orla Code Standards](https://github.com/orladigital/orla-code-standards-mcp)
- [DESIGN.md](./DESIGN.md) - Decisões de design deste projeto
- [PEP 8](https://pep8.org/) - Guia de estilo Python

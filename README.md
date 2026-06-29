# Athenas — Suite de Performance JMeter

Suite completa de testes de performance para a API REST do Athenas.  
Ferramenta: **Apache JMeter 5.6+**  
Plano de testes: `Athenas_Suite_Performance.jmx`

---

## Pré-requisitos

| Requisito | Versão mínima |
|-----------|--------------|
| JDK | 11+ |
| Apache JMeter | 5.6+ |
| API Athenas em execução | `http://localhost:3000` |

> **Instalar JMeter:**  
> ```bash
> brew install jmeter
> # ou baixar em https://jmeter.apache.org/download_jmeter.cgi
> ```

---

## Estrutura

```
tests/jmeter/
├── Athenas_Suite_Performance.jmx   # Plano de testes principal
├── data/
│   └── usuarios_carga.csv          # Credenciais para os Thread Groups de carga
├── results/                        # Criada automaticamente pelo JMeter
│   └── summary_report.jtl          # Resultado gerado após execução
└── README.md
```

---

## Thread Groups

| ID | Nome | VUs | Duração | Ramp-up | Habilitado |
|----|------|-----|---------|---------|-----------|
| TG-01 | SMOKE | 1 | 1 iteração | 0s | Sim |
| TG-02 | CARGA LEVE | 10 | 2 min | 30s | Não |
| TG-03 | CARGA MODERADA | 30 | 5 min | 60s | Não |
| TG-04 | SPIKE | 100 | 30s | 0s | Não |
| TG-05 | ENDURANCE | 20 | 10 min | 60s | Não |

---

## SLAs configurados

| Tipo de requisição | SLA |
|-------------------|-----|
| Login (POST /api/login) | < 800ms |
| Leituras (GET) | < 500ms |
| Escritas (POST) | < 1000ms |
| Spike (qualquer) | sem HTTP 5xx |

---

## Execução

### 1. Interface Gráfica (desenvolvimento / debug)

```bash
jmeter -t tests/jmeter/Athenas_Suite_Performance.jmx
```

Na GUI, habilite somente o Thread Group desejado e clique em **Run > Start**.

### 2. Modo headless / CI-CD (recomendado para pipelines)

**Smoke test (TG-01 — padrão habilitado):**
```bash
mkdir -p tests/jmeter/results

jmeter -n \
  -t tests/jmeter/Athenas_Suite_Performance.jmx \
  -l tests/jmeter/results/summary_report.jtl \
  -e -o tests/jmeter/results/html-report
```

**Carga Leve (TG-02 — habilitar via propriedade):**
```bash
jmeter -n \
  -t tests/jmeter/Athenas_Suite_Performance.jmx \
  -JTGTWO_ENABLED=true \
  -l tests/jmeter/results/carga_leve.jtl \
  -e -o tests/jmeter/results/carga_leve-report
```

> Dica: para habilitar um Thread Group específico sem abrir a GUI, use a aba  
> *Test Plan > Thread Group > Enable* antes de salvar o JMX, ou duplique o  
> arquivo com o grupo desejado habilitado.

### 3. Verificar relatório HTML

Após a execução com `-e -o`, abra:

```
tests/jmeter/results/html-report/index.html
```

---

## Dados de teste

O arquivo `data/usuarios_carga.csv` contém 30 linhas de credenciais usadas  
pelos Thread Groups de carga (TG-02 a TG-05).  
Todas as linhas apontam para `admin@athenas.com / admin123` por padrão.

Para testes com múltiplos usuários reais, edite o CSV com credenciais válidas  
no banco de dados:

```csv
email,senha
usuario1@empresa.com,senha1
usuario2@empresa.com,senha2
...
```

---

## Endpoints cobertos

| TC | Método | Endpoint | Thread Groups |
|----|--------|----------|--------------|
| TC-PERF-001 | POST | /api/login | TG-01 ao TG-05 |
| TC-PERF-002 | GET | /api/usuarios | TG-01 |
| TC-PERF-003 | GET | /api/pdis | TG-01, TG-02, TG-03, TG-05 |
| TC-PERF-004 | GET | /api/noticias | TG-01 ao TG-05 |
| TC-PERF-005 | GET | /api/quiz | TG-01 ao TG-03 |
| TC-PERF-006 | POST | /api/pdis | TG-01, TG-03 |
| TC-PERF-007 | POST | /api/feedbacks | TG-01 |
| TC-PERF-008 | POST | /api/suporte | TG-01 |

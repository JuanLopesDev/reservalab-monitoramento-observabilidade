# ReservaLab — reservas e observabilidade

Aplicação didática em Django para reservar laboratórios de informática, com métricas de negócio e HTTP coletadas por Prometheus e painel provisionado no Grafana.

> **Adaptação pedida para o passo 9:** o enunciado usa Node Exporter para uma VM Linux. Este projeto usa o `windows_exporter` instalado no Windows físico onde o Docker Desktop está rodando. Assim, CPU, memória e discos exibidos no painel são os da máquina Windows hospedeira. Se o computador hospedeiro for Linux, consulte a seção “Se a máquina física for Linux”.

## O que o sistema faz

- Lista e permite cadastrar laboratórios; três exemplos são criados automaticamente.
- Cria reservas com responsável, contato, intervalo de data/hora e finalidade.
- Bloqueia intervalos sobrepostos para o mesmo laboratório. Horários encostados são permitidos (por exemplo, 14:00–15:00 e 15:00–16:00).
- Permite cancelar ou finalizar reservas.
- Guarda os dados SQLite em volume Docker persistente.
- Expõe métricas Prometheus em `/metrics`, logs no console do container, `/demo/erro/` (500 intencional) e `/demo/lento/` (espera de três segundos).
- Provisiona um dashboard Grafana com dez painéis e regras Prometheus de disponibilidade e latência.

## Arquitetura

```text
Navegador ──> Django (localhost:8000) ──> SQLite (volume persistente)
                   │ /metrics
                   ▼
              Prometheus (localhost:9090) ──> windows_exporter na máquina física (:9182)
                   ▲
                   │ fonte de dados
              Grafana (localhost:3000)
```

Na máquina Windows o Prometheus, dentro do Docker, alcança o exporter do host pelo DNS especial `host.docker.internal`. `windows_exporter` é o coletor nativo para Windows; Node Exporter é destinado a sistemas Unix/Linux.

## Requisitos

- Windows 10/11 com Docker Desktop e Docker Compose v2 (WSL 2 habilitado).
- PowerShell. Permissão de administrador só é necessária para instalar o exporter e criar uma regra de firewall.
- Acesso local às portas 8000, 9090, 3000 e 9182. Não publique essas portas para a internet.

## Passo a passo para executar no Windows físico

### 1. Abrir o projeto

Abra o PowerShell na pasta do projeto (a mesma que contém `compose.yml` e `Dockerfile`). Confira se o Docker Desktop está iniciado:

```powershell
docker compose version
docker info
```

### 2. Instalar o coletor da máquina física (passo 9 adaptado)

Baixe o instalador MSI da versão estável publicada pelo projeto windows_exporter. A página oficial de releases está em [github.com/prometheus-community/windows_exporter/releases](https://github.com/prometheus-community/windows_exporter/releases). Use o MSI x64 da versão estável mais recente e instale com os coletores padrão (incluem CPU, memória e logical disk). O serviço normalmente inicia automaticamente na porta 9182.

Para conferir no PowerShell:

```powershell
Get-Service windows_exporter
Invoke-WebRequest http://localhost:9182/metrics -UseBasicParsing | Select-Object -ExpandProperty StatusCode
```

O segundo comando deve retornar status HTTP `200`. Para confirmar que as métricas estão no endpoint:

```powershell
(Invoke-WebRequest http://localhost:9182/metrics -UseBasicParsing).Content | Select-String 'windows_cpu_time_seconds_total|windows_memory_physical|windows_logical_disk_(free|size)_bytes' | Select-Object -First 10
```

Se a instalação perguntar quais coletores ativar, mantenha pelo menos `cpu`, `memory` e `logical_disk` ativos. O dashboard usa os nomes de métricas documentados pelo exporter.

### 3. Permitir acesso local do Docker ao exporter (somente se necessário)

O Prometheus usa `host.docker.internal:9182`. Em muitas instalações o firewall já permite a conexão. Se em Prometheus aparecer `maquina-fisica-windows` como `DOWN`, abra o PowerShell como administrador e crie uma regra de entrada limitada à rede privada/local:

```powershell
New-NetFirewallRule -DisplayName "windows_exporter Prometheus local" -Direction Inbound -Protocol TCP -LocalPort 9182 -Action Allow -Profile Private
```

Não configure encaminhamento de porta no roteador. A coleta é feita pelo Docker local na sua máquina.

### 4. Construir e iniciar todos os serviços

Na raiz do projeto:

```powershell
docker compose up -d --build
```

Esse comando cria os volumes, instala dependências Python dentro da imagem, aplica migrações do Django, cadastra laboratórios de exemplo sem duplicar e inicia Django, Prometheus e Grafana.

### 5. Conferir os containers

```powershell
docker compose ps
docker compose logs -f web
```

Pare o acompanhamento dos logs com `Ctrl+C` (isso não para os containers). Os registros de reserva, conflito, cancelamento e erro aparecem no serviço `web`.

### 6. Abrir as telas

- Sistema: [http://localhost:8000](http://localhost:8000)
- Métricas da aplicação: [http://localhost:8000/metrics](http://localhost:8000/metrics)
- Prometheus: [http://localhost:9090](http://localhost:9090)
- Estado dos alvos: [http://localhost:9090/targets](http://localhost:9090/targets)
- Alertas: [http://localhost:9090/alerts](http://localhost:9090/alerts)
- Grafana: [http://localhost:3000](http://localhost:3000) — usuário `admin`, senha `admin`

O dashboard “ReservaLab · Aplicação e máquina física” é provisionado automaticamente. No primeiro acesso, selecione a pasta ReservaLab caso o Grafana não o abra diretamente.

### 7. Usar o sistema de reservas

1. Na página inicial, clique **Nova reserva**.
2. Escolha um laboratório, escreva o nome do responsável e informe início e fim. E-mail e finalidade são opcionais.
3. Salve. A reserva aparece na agenda e a métrica `reservas_created_total` aumenta.
4. Tente criar outra reserva para o mesmo laboratório com horários que se cruzem. A aplicação mostra o conflito, incrementa `reservas_conflicts_total` e grava `reservation_conflict` nos logs.
5. Nas ações da reserva ativa, use ✓ para finalizar ou × para cancelar. A métrica de cancelamento ou conclusão aumenta.

### 8. Demonstrar erro e latência

Abra estas rotas no navegador:

- [http://localhost:8000/demo/erro/](http://localhost:8000/demo/erro/) responde HTTP 500 e registra `planned_error_demo`. Veja o painel de erros e as séries `reservas_http_errors_total` e `reservas_http_requests_total`.
- [http://localhost:8000/demo/lento/](http://localhost:8000/demo/lento/) espera três segundos. O histograma `reservas_http_request_duration_seconds` registra a demora; observe o painel p95. Uma visita isolada pode não disparar o alerta de latência, que exige p95 acima de 2 s por 2 minutos.

Atualização do Prometheus ocorre a cada 15 segundos; espere alguns ciclos após gerar tráfego. Para ver logs sem seguir continuamente:

```powershell
docker compose logs --tail 100 web
```

### 9. Confirmar a coleta da máquina física

Em [Prometheus Targets](http://localhost:9090/targets), confira `maquina-fisica-windows` como **UP**. No Grafana, veja CPU, memória física, espaço livre por volume e o painel de disponibilidade do coletor. Se estiver **DOWN**, confira se o serviço está em execução, abra `http://localhost:9182/metrics` no host e revise o firewall privado.

As consultas usadas no dashboard são:

```promql
# CPU ocupada (%), média dos núcleos
100 * (1 - avg by (instance) (rate(windows_cpu_time_seconds_total{mode="idle"}[5m])))

# Memória física em uso (%)
100 * (1 - windows_memory_physical_free_bytes / windows_memory_physical_total_bytes)

# Percentual livre por volume
100 * windows_logical_disk_free_bytes / windows_logical_disk_size_bytes
```

### 10. Demonstrar o alerta configurado

O arquivo `prometheus/alerts.yml` define `ReservaLabIndisponivel`: dispara quando o Prometheus não coleta a aplicação por 1 minuto. A condição ajuda a detectar uma falha visível ao usuário. Também há `LatenciaElevada`, que dispara quando o p95 supera 2 segundos por 2 minutos. Para demonstrar disponibilidade, pare apenas o serviço web:

```powershell
docker compose stop web
```

Depois de pelo menos um minuto e do próximo ciclo de avaliação, abra [Prometheus Alerts](http://localhost:9090/alerts); `ReservaLabIndisponivel` deve ficar `FIRING`. Para restaurar:

```powershell
docker compose start web
```

### 11. Gravar a demonstração exigida

Sugestão de sequência para o vídeo curto: criar uma reserva válida; mostrar a métrica crescendo; tentar uma reserva conflitante; localizar os logs; abrir o erro planejado e o painel de erros; abrir a rota lenta e o painel de latência; mostrar CPU/memória/disco da máquina física; por fim, parar o serviço web para mostrar o alerta e iniciá-lo novamente.

### 12. Encerrar ou reiniciar

```powershell
# Parar os containers, preservando o banco e os dados de métricas
docker compose down

# Iniciar novamente
docker compose up -d

# Apagar também os volumes e todos os dados salvos (ação irreversível)
docker compose down -v
```

Não execute `down -v` se quiser manter reservas, histórico do Prometheus e dados do Grafana.

## Se a máquina física for Linux

Este `compose.yml` está preparado para Windows + Docker Desktop. Em uma máquina Linux física, instale Node Exporter como serviço no host, publique-o somente na interface local acessível pelo Docker e altere o alvo Prometheus para `host.docker.internal:9100` (ou o gateway de host usado pela sua instalação). Os nomes de métricas e consultas do painel precisam mudar para `node_cpu_seconds_total`, `node_memory_MemAvailable_bytes`, `node_memory_MemTotal_bytes` e `node_filesystem_*`. Essa alternativa não se aplica ao caso Windows descrito acima.

## Métricas e logs

| Nome | Tipo | O que demonstra |
|---|---|---|
| `reservas_http_requests_total` | Counter | Requisições HTTP por método, rota e status |
| `reservas_http_errors_total` | Counter | Respostas HTTP 4xx/5xx |
| `reservas_http_request_duration_seconds` | Histogram | Latência e quantis por rota |
| `reservas_created_total` | Counter | Reservas criadas |
| `reservas_cancelled_total` | Counter | Reservas canceladas |
| `reservas_conflicts_total` | Counter | Tentativas de horário conflitante |
| `reservas_completed_total` | Counter | Reservas finalizadas |
| `reservas_application_up` | Gauge | Processo Django inicializado |
| `up{job="reserva-lab"}` | Gauge Prometheus | Aplicação respondendo ao scrape |
| Métricas `windows_*` | diversos | CPU, memória e disco do Windows físico |

Os logs são enviados para stdout/stderr do container, não contêm senha nem token e podem ser consultados por `docker compose logs web`.

## Arquivos importantes

- `reservas/models.py`, `forms.py`, `views.py`: regras de reserva, formulários e interface.
- `reservas/metrics.py`, `middleware.py`: contadores, histograma HTTP e observação de erros.
- `prometheus/prometheus.yml`, `alerts.yml`: alvos, intervalos e condições de alerta.
- `grafana/provisioning/`: datasource e dashboard carregados automaticamente.
- `grafana/dashboards/reservalab.json`: dashboard com disponibilidade, reservas, conflitos/cancelamentos, erros, latência, CPU, memória e disco.
- `compose.yml`, `Dockerfile`: execução reproduzível do ambiente.

## Limites para uso real

Este é um trabalho acadêmico local: o Django `runserver`, `DEBUG=1`, a senha padrão do Grafana e o SQLite são escolhas de demonstração. Não exponha essas portas à internet nem reutilize as senhas; para produção, troque credenciais, use servidor WSGI/ASGI apropriado, banco gerenciado e controles de acesso.

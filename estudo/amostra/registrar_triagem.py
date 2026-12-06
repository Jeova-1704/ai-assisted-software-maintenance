"""Registro da triagem documental de 11/11/2026 (Seção 4 do protocolo v2) e geração da amostra final.

Cada issue examinada, na ordem do sorteio, recebe uma decisão. Critérios: C1 reproduzível no commit de partida;
C3 verificável por PHPUnit na infraestrutura de testes do projeto; C4 sem serviços externos; E7 enunciado suficiente;
E8 não é segurança; E9 o PR que fechou a issue pertence ao próprio repositório (critério acrescentado na triagem).

Uso: python estudo/amostra/registrar_triagem.py   (grava triagem.csv e amostra_final.csv nesta pasta)
"""
import csv
import pathlib

PASTA = pathlib.Path(__file__).resolve().parent

# issue: (decisao, criterio, motivo, classificacao ISO 14764 das incluídas)
KANBOARD = {
    4913: ("descartada", "C1", "bloqueio do SQLite sob requisições concorrentes; não é reproduzível de forma determinística", ""),
    4952: ("incluida", "", "adição de etiquetas em lote verificável no modelo", "perfectiva"),
    4748: ("incluida", "", "links externos perdidos na tarefa recorrente, verificável no modelo", "corretiva"),
    5151: ("incluida", "", "procedimento da API não move tarefa fechada", "corretiva"),
    5918: ("descartada", "E8", "autorização na API (controle de acesso)", ""),
    4789: ("incluida", "", "filtro por categoria de nome numérico", "corretiva"),
    5297: ("incluida", "", "ação automática não registra a movimentação de coluna", "corretiva"),
    4163: ("incluida", "", "ação automática ignorada ao mudar de raia e coluna", "corretiva"),
    5250: ("incluida", "", "rota com reescrita de URL aponta para a página errada", "corretiva"),
    5383: ("incluida", "", "resposta da API com aviso PHP para projeto inexistente", "corretiva"),
    5486: ("descartada", "C3", "correção apenas em template de formulário", ""),
    3811: ("incluida", "", "tempo da tarefa não atualizado ao remover subtarefa; enunciado sugere a solução", "corretiva"),
    5367: ("descartada", "C4", "depende do servidor IIS do Windows", ""),
    5931: ("descartada", "C1", "depreciação do PHP 8.5 com MySQL; o ambiente usa PHP 8.3 e SQLite", ""),
    3879: ("incluida", "", "lote JSON-RPC com erro retorna resposta única; biblioteca embutida", "corretiva"),
    4079: ("descartada", "E7", "pedido vago de reescrita de todas as rotas, incluindo as de plugins externos", ""),
    5393: ("incluida", "", "API ignora creator_id na criação de tarefa; enunciado sugere a solução", "perfectiva"),
    5463: ("descartada", "C3", "correção apenas em template do modal de comentário", ""),
    5526: ("descartada", "C1", "aviso depende de um PNG com perfil ICC específico e da versão da libpng", ""),
    4253: ("incluida", "", "duplicação de projeto não copia links externos", "perfectiva"),
    4989: ("incluida", "", "parâmetros de prioridade na criação de projeto pela API", "perfectiva"),
    5087: ("incluida", "", "traduções de plugin perdidas ao notificar; enunciado sugere a solução", "corretiva"),
    5810: ("incluida", "", "busca textual em descrição e comentários", "perfectiva"),
    4949: ("incluida", "", "busca sem distinção de maiúsculas em caracteres acentuados no SQLite", "corretiva"),
    5895: ("incluida", "", "creator_id opcional no envio de arquivos pela API; enunciado sugere a solução", "perfectiva"),
    # reservas e sequência da ordem
    4950: ("incluida", "", "busca por etiqueta com curinga", "corretiva"),
    5017: ("incluida", "", "referência #número não vira link no Markdown", "corretiva"),
    4358: ("incluida", "", "busca de usuário por e-mail", "perfectiva"),
    4592: ("incluida", "", "cor da etiqueta pela API", "perfectiva"),
    5779: ("descartada", "C3", "correção apenas em template", ""),
    5167: ("descartada", "C3", "correção apenas em templates do quadro", ""),
    5642: ("descartada", "C4", "depende de autenticação externa por OAuth", ""),
    5265: ("descartada", "C1", "depende dos arquivos da imagem Docker oficial", ""),
    5112: ("incluida", "", "data inválida com formato personalizado no PHP 8.2 ou superior", "corretiva"),
    5164: ("descartada", "C1", "as migrações rodaram sem erro no commit de partida (teste executado em 11/11/2026)", ""),
    4740: ("incluida", "", "fechar todas as tarefas da coluna só considera a primeira raia", "corretiva"),
    5401: ("descartada", "C3", "correção em template e CSS", ""),
    5514: ("incluida", "", "nova moeda (sol peruano)", "perfectiva"),
    5645: ("incluida", "", "link público do quadro na API", "perfectiva"),
}
FRESHRSS = {
    7880: ("descartada", "E7", "pedido amplo de controle sobre Retry-After, dependente de serviços externos", ""),
    7368: ("descartada", "C3", "comportamento no script da API GReader, sem infraestrutura de teste unitário", ""),
    6491: ("descartada", "C4", "depende de site externo que exige cookie de consentimento", ""),
    7718: ("incluida", "", "anexos (enclosures) não atualizados no artigo", "corretiva"),
    7652: ("descartada", "C3", "ícone na página HTML compartilhada (script de API)", ""),
    8367: ("descartada", "C3", "comportamento no controlador de etiquetas", ""),
    5934: ("incluida", "", "página de arquivamento em branco por erro na configuração do usuário", "corretiva"),
    9188: ("descartada", "C3", "comportamento no controlador de configuração", ""),
    9485: ("descartada", "C1", "depende de plataforma de 32 bits", ""),
    6088: ("descartada", "E7", "relato vago de lentidão após atualização", ""),
    6788: ("incluida", "", "marcar como lido não considera etiquetas geradas na raspagem", "corretiva"),
    6949: ("incluida", "", "search: em regras de marcar como lido", "corretiva"),
    8347: ("incluida", "", "contagem de não lidos por categoria", "corretiva"),
    8441: ("descartada", "E7", "feed externo que quebra a lista; o autor não consegue fornecer reprodução", ""),
    5209: ("incluida", "", "imagens de anexos ausentes no conteúdo da API Fever", "corretiva"),
    7604: ("descartada", "C4", "renderização de newsletter de serviço externo", ""),
    8364: ("descartada", "E9", "o PR que fechou a issue pertence a outro repositório", ""),
    5053: ("descartada", "C1", "depende de PHP sem a extensão syslog", ""),
    8650: ("descartada", "C3", "gancho chamado no controlador de feeds", ""),
    5227: ("incluida", "", "erro de tipo nas estatísticas por feed nulo", "corretiva"),
    6905: ("incluida", "", "estatística de repartição deve informar o período", "perfectiva"),
    6236: ("incluida", "", "ação de filtro corrompe as configurações de origem do feed", "corretiva"),
    7737: ("descartada", "C4", "depende de hub WebSub externo", ""),
    9281: ("descartada", "C1", "redirecionamentos dependentes da hospedagem compartilhada", ""),
    6331: ("incluida", "", "aplicar marcar como lido a artigos atualizados", "perfectiva"),
    # reservas e sequência da ordem
    5432: ("incluida", "", "compartilhamento Linkding com título", "perfectiva"),
    5018: ("incluida", "", "URL de compartilhamento do Lemmy", "corretiva"),
    5982: ("descartada", "C1", "tempo esgotado na exportação depende do volume de dados do usuário", ""),
    7681: ("descartada", "C1", "perda aleatória do arquivo de configuração", ""),
    5252: ("descartada", "C3", "comportamento no controlador de feeds", ""),
    6360: ("incluida", "", "consulta do usuário exibida de forma diferente conforme o fluxo", "corretiva"),
    5976: ("descartada", "C1", "depende do PHP 7.4", ""),
    8671: ("descartada", "C3", "comportamento no controlador de artigos", ""),
    8892: ("descartada", "C4", "depende do conteúdo de feed externo", ""),
    5310: ("descartada", "C1", "depende da imagem Docker para ARM", ""),
    6584: ("descartada", "E9", "o PR que fechou a issue pertence a outro repositório", ""),
    5928: ("incluida", "", "erro de tipo no modelo de feed", "corretiva"),
    6744: ("descartada", "C4", "rede IPv6 e lista de extensões no GitHub", ""),
    7984: ("incluida", "", "link de ajuda do compartilhamento Linkding", "corretiva"),
    8026: ("descartada", "C3", "saída do script de linha de comando", ""),
    6512: ("descartada", "C4", "atualização pela web depende de git e da rede", ""),
    8129: ("incluida", "", "API GReader devolve itens vazios por erro na consulta de artigos", "corretiva"),
    7013: ("descartada", "C3", "comportamento no script da API GReader", ""),
    8291: ("descartada", "C3", "saída do script de atualização", ""),
    6837: ("incluida", "", "compartilhamento pelo Telegram", "perfectiva"),
    5081: ("descartada", "C3", "comportamento nos controladores de feeds", ""),
    7006: ("descartada", "C4", "eventos disparados na busca HTTP do feed", ""),
    6370: ("incluida", "", "arquivos de trava compartilhados entre instâncias", "corretiva"),
    6433: ("descartada", "C3", "exportação OPML no controlador", ""),
    3636: ("descartada", "C3", "script de limpeza em linha de comando", ""),
    5285: ("incluida", "", "URL de compartilhamento do Buffer", "corretiva"),
    5838: ("descartada", "C4", "depende do HTML de sites externos", ""),
    6582: ("descartada", "C3", "script de backup em linha de comando", ""),
    8570: ("descartada", "C4", "depende do MySQL", ""),
    8053: ("incluida", "", "compartilhamento com Nextcloud Bookmarks", "perfectiva"),
    7038: ("descartada", "C4", "depende de respostas HTTP de servidor externo", ""),
    8857: ("descartada", "C3", "comportamento no controlador e no script de consulta", ""),
    8252: ("incluida", "", "artigos novos não exibidos por erro na consulta de feeds", "corretiva"),
    8206: ("descartada", "C3", "problema de desempenho, difícil de verificar por teste unitário", ""),
    3970: ("descartada", "C3", "erros de JavaScript e do controlador de usuário", ""),
    4338: ("incluida", "", "URLs longas de feed truncadas", "corretiva"),
    1868: ("descartada", "C3", "comportamento no script da API GReader", ""),
    6109: ("descartada", "E7", "resultados divergentes entre filtros sem reprodução determinística", ""),
    6991: ("descartada", "C4", "raspagem de páginas externas", ""),
    5233: ("descartada", "C1", "depende de plataforma de 32 bits", ""),
    7885: ("descartada", "C3", "scripts de entrada e controlador de extensões", ""),
    2997: ("descartada", "C4", "depende de servidor SMTP", ""),
    7594: ("incluida", "", "nível de log configurável", "perfectiva"),
    8374: ("descartada", "C4", "depende de servidor HTTP com Content-Encoding inválido", ""),
    5707: ("descartada", "C1", "depende do MariaDB e de carga elevada", ""),
    7374: ("descartada", "C1", "depende de plataforma ARMv7 de 32 bits", ""),
    7647: ("descartada", "C1", "depende da hospedagem do usuário", ""),
    6204: ("descartada", "C1", "erro no instalador dependente do ambiente", ""),
    7110: ("incluida", "", "prioridade de ganchos de extensões", "perfectiva"),
    5270: ("incluida", "", "formulário de login ausente por URL serializada nula", "corretiva"),
}

campos = ["projeto", "ordem", "issue", "pr", "estrato", "papel_sorteio", "decisao", "criterio", "motivo",
          "classificacao", "tem_teste_humano", "arquivos_producao", "linhas", "commit_merge", "fechada", "titulo"]
triagem, final = [], []
for projeto, decisoes in (("kanboard", KANBOARD), ("freshrss", FRESHRSS)):
    ordem = list(csv.DictReader(open(PASTA / f"ordem_{projeto}.csv", encoding="utf-8")))
    vistas = set()
    for x in ordem:
        n = int(x["issue"])
        if n not in decisoes:
            continue
        vistas.add(n)
        decisao, criterio, motivo, classificacao = decisoes[n]
        linha = {"projeto": projeto, "ordem": x["ordem"], "issue": x["issue"], "pr": x["pr"], "estrato": x["estrato"],
                 "papel_sorteio": x["papel"] or "sequencia", "decisao": decisao, "criterio": criterio, "motivo": motivo,
                 "classificacao": classificacao, "tem_teste_humano": x["tem_teste_humano"],
                 "arquivos_producao": x["arquivos_producao"], "linhas": x["linhas"], "commit_merge": x["commit_merge"],
                 "fechada": x["fechada"], "titulo": x["titulo"]}
        triagem.append(linha)
        if decisao == "incluida":
            final.append(linha)
    assert vistas == set(decisoes), set(decisoes) - vistas
    incluidas = [l for l in final if l["projeto"] == projeto]
    print(projeto, "examinadas:", len(vistas), "incluídas:", len(incluidas),
          {e: sum(1 for l in incluidas if l["estrato"] == e) for e in ("facil", "media", "dificil")})

for nome, linhas in (("triagem.csv", triagem), ("amostra_final.csv", final)):
    with open(PASTA / nome, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)

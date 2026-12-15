#!/usr/bin/env python3
"""Gera o conteúdo dos 2 códigos carregadores do painel (painel/cabecalho.html e painel/rodape.html)
e o das tags da prévia do link nas redes (painel/compartilhar.html, 2 códigos: home e categorias).

Cada arquivo de dist/ é chamado pelo commit mais antigo que tem exatamente o conteúdo atual dele (git log --find-object),
assim, depois de uma mudança, o celular do cliente só baixa de novo o arquivo que mudou.
Rode depois do commit + push:   python3 ferramentas/carregador.py
"""
import os, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'suedgrisoni/lojabit-site'
CDN = 'https://cdn.jsdelivr.net/gh/' + REPO
RESERVA = 'https://fastly.jsdelivr.net/gh/' + REPO   # se o cdn.jsdelivr.net falhar


def raso(sha):
    """Clone raso (--depth): o commit mais antigo que veio parece ter mudado todos os arquivos, e o carregador apontaria
    para o commit errado. Nesse caso para e pede para buscar mais histórico."""
    f = os.path.join(RAIZ, '.git', 'shallow')
    return os.path.exists(f) and sha in open(f).read().split()


def commit_de(arquivo):
    r = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'dist/' + arquivo], cwd=RAIZ, capture_output=True, text=True)
    sha = r.stdout.strip()
    if not sha:
        sys.exit(f'dist/{arquivo} ainda não tem commit — faça o commit e o push antes')
    if raso(sha):
        sys.exit(f'dist/{arquivo}: o histórico deste clone é curto demais para achar o commit certo — '
                 'rode  git fetch --depth=500 origin main  e tente de novo')
    pend = subprocess.run(['git', 'status', '--porcelain', '--', 'dist/' + arquivo], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    if pend:
        sys.exit(f'dist/{arquivo} mudou e não foi para o commit — faça o commit e o push antes')
    # 29/11/2026: se o arquivo voltou a ser IGUAL a uma versão antiga (ex.: build que só re-minificou e foi desfeito),
    # aponta para o commit mais antigo que já tinha exatamente este conteúdo — assim o endereço não muda à toa e o
    # carregador do painel só muda quando o arquivo muda de verdade.
    blob = subprocess.run(['git', 'rev-parse', f'{sha}:dist/{arquivo}'], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    if blob:
        cs = subprocess.run(['git', 'log', '--format=%H', '--find-object=' + blob, '--', 'dist/' + arquivo], cwd=RAIZ,
                            capture_output=True, text=True).stdout.split()
        for c in reversed(cs):  # do mais antigo para o mais novo: o primeiro que tem o conteúdo igual
            if raso(c): break
            igual = subprocess.run(['git', 'rev-parse', f'{c}:dist/{arquivo}'], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
            if igual == blob:
                return c
    return sha


def url(base, arquivo):
    return f'{base}@{commit_de(arquivo)}/dist/{arquivo}'


def css(arquivo):
    return (f'<link rel="stylesheet" href="{url(CDN, arquivo)}" crossorigin '
            f'onerror="this.onerror=null;this.href=this.href.replace(\'//cdn.\',\'//fastly.\')">')


def js(arquivo, marca):
    return (f'<script src="{url(CDN, arquivo)}" crossorigin></script>\n'
            f'<script>window.{marca}||document.write(\'<script src="{url(RESERVA, arquivo)}" crossorigin><\\/script>\')</script>')


# Foto principal do produto no celular (é o "maior bloco" da página, LCP): a Loja Integrada põe loading="lazy" nela,
# então o navegador só começa a baixar depois de montar a página. Aqui ela começa a baixar já no cabeçalho, com prioridade alta.
# O endereço vem do og:image (800x800) trocado pelo tamanho que a galeria do celular vai mostrar (o mesmo arquivo da foto
# principal, conferido em 60 produtos). Desde 14/11/2026 (Nitidez das fotos, src/1799008) a galeria do celular pede a foto
# nítida: largura da tela x densidade (até 3; 1,5 no modo economia de dados), no mesmo degrau de tamanhos do 1799008
# (600, 800, 1000, 1200 ou 2500 = arquivo inteiro de 1448 px). Se a 600x700 já basta (tela de densidade 1) ou se a nitidez
# está desligada neste aparelho (?lbnit=0), continua 600x700, como antes.
# Só em telas até 979 px (no computador a galeria usa outra foto) e só em página de produto (og:image com /produto/).
FOTO = ('<script>!function(d){try{if(screen.width>979)return;var m=d.querySelector(\'meta[property="og:image"]\'),u=m&&m.content||"";'
        'if(u.indexOf("/produto/")<0)return;var p=Math.min(window.devicePixelRatio||1,3),z="600x700",t=[600,800,1000,1200,2500],n,i,k;'
        'try{if(navigator.connection&&navigator.connection.saveData)p=Math.min(p,1.5)}catch(e){}'
        'n=screen.width*p*.97;for(i=0;i<t.length;i++){k=t[i]>=2500?1448:t[i];if(k>=n||t[i]>=2500)break}'
        'try{if(localStorage.getItem("lbnit")==="0")k=0}catch(e){}if(k>630)z=t[i]+"x"+t[i];'
        'u=u.replace(/\\/\\d+x\\d+\\//,"/"+z+"/");var l=d.createElement("link");l.rel="preload";l.as="image";'
        'l.href=u;l.setAttribute("fetchpriority","high");d.head.appendChild(l)}catch(e){}}(document)</script>')


# Prévia do link nas redes (WhatsApp, Instagram, Facebook, Telegram, X) da página inicial e das categorias: a Loja Integrada
# põe como og:image o logo (499x138), pequeno demais para os apps, e a prévia saía sem foto. Este bloco vai no painel em 2
# códigos de cabeçalho ("Página inicial" e "Página da categoria"), não no carregador geral, para não disputar com a foto do
# produto. Os apps ficam com a primeira imagem válida, que passa a ser esta. Detalhes em ferramentas/compartilhar/LEIA.md.
IMG_COMPARTILHAR = 'social/compartilhar-1200x630.jpg'
ALT_COMPARTILHAR = '@LOJABIT: perfumes árabes, de nicho e importados, em frasco ou decant, e relógios originais. Volta Redonda, desde 2014.'


def compartilhar():
    r = subprocess.run(['git', 'log', '-1', '--format=%H', '--', IMG_COMPARTILHAR], cwd=RAIZ, capture_output=True, text=True)
    sha = r.stdout.strip()
    if not sha or raso(sha):
        return None
    u = f'{CDN}@{sha}/{IMG_COMPARTILHAR}'
    return '\n'.join([
        '<!-- LOJABIT: imagem da prévia do link nas redes (home e categorias). Fonte: github.com/' + REPO + ' (ferramentas/compartilhar) -->',
        f'<meta property="og:image" content="{u}">',
        f'<meta property="og:image:secure_url" content="{u}">',
        '<meta property="og:image:type" content="image/jpeg">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{ALT_COMPARTILHAR}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:image" content="{u}">',
        f'<meta name="twitter:image:alt" content="{ALT_COMPARTILHAR}">',
    ])


# 15/12/2026: carregador que se atualiza sozinho (pedido do Nevander: "não precisar ficar trocando nada no painel").
# O painel guarda só as versões "de fábrica" (P). A versão em uso fica no celular (localStorage "lbVer"); depois que a página
# carrega (+3 s, no máximo a cada 10 min) o carregador busca painel/versoes.json no GitHub (raw, cache de 5 min; reserva:
# jsDelivr @main) e guarda a lista nova + pede ao navegador para já baixar (prefetch) só os arquivos que mudaram.
# Na página seguinte usa os novos, do cache: a mesma rapidez de hoje (endereços presos a commit, cache de 1 ano).
# Para publicar: commit de dist/ + painel/versoes.json no main. Para voltar atrás: versoes.json com "t" maior e os commits antigos.
# Proteções: só aceita commits de 40 letras/números e "t" >= o do painel; se o arquivo não carregar (cdn e fastly),
# volta para a versão de fábrica e apaga a lista guardada.
ARQS = ['cab.css', 'cab.js', 'rod.css', 'rod.js']
RAW = 'https://raw.githubusercontent.com/' + REPO + '/main/painel/versoes.json'


def versoes():
    v = {a: commit_de(a) for a in ARQS}
    ts = [int(subprocess.run(['git', 'log', '-1', '--format=%ct', c], cwd=RAIZ, capture_output=True, text=True).stdout.strip() or 0) for c in v.values()]
    return dict(t=max(ts), **v)


def base(P):
    """Define lbV (versões em uso), lbU (endereço), lbS (reserva de script) e lbC (reserva de estilo). Vai no cabeçalho e no rodapé
    (o rodapé só usa o seu se o do cabeçalho não rodou)."""
    import json
    return ('!function(w,d){if(w.lbU)return;var C="https://cdn.jsdelivr.net/gh/' + REPO + '@",F="https://fastly.jsdelivr.net/gh/' + REPO + '@",'
            'P=' + json.dumps(P, separators=(',', ':')) + ',V=P,s;'
            'w.lbBom=function(o){if(!o||!(o.t>=P.t))return 0;for(var k in P)if(k!="t"&&!/^[0-9a-f]{40}$/.test(o[k]))return 0;return 1};'
            'try{if(!/[?&]lbver=0/.test(location.search)){s=JSON.parse(localStorage.getItem("lbVer"));if(w.lbBom(s))V=s}}catch(e){}'
            'w.lbV=V;w.lbVP=P;w.lbU=function(a,f){return(f?F:C)+(f==2?P:w.lbV)[a]+"/dist/"+a};'
            'function z(){if(w.lbV!==P){try{localStorage.removeItem("lbVer")}catch(e){}w.lbV=P}}'
            'w.lbS=function(a,n){if(n<2)return d.write(\'<script src="\'+w.lbU(a,1)+\'" crossorigin><\\/script>\');'
            'var e=d.createElement("script");e.src=w.lbU(a);e.crossOrigin="anonymous";'
            'e.onerror=function(){z();var x=d.createElement("script");x.src=w.lbU(a,2).replace(F,C);x.crossOrigin="anonymous";d.head.appendChild(x)};'
            '(d.head||d.documentElement).appendChild(e)};'
            'w.lbC=function(l,a){if(l.lbF){if(l.lbF>1)return;l.lbF=2;z();l.href=w.lbU(a,2).replace(F,C);return}l.lbF=1;l.href=w.lbU(a,1)}'
            '}(window,document);')


def carga(a, b, marca):
    return ('<script>' + '{BASE}' + 'document.write(\'<link rel="stylesheet" href="\'+lbU("' + a + '")+\'" crossorigin onerror="lbC(this,\\\'' + a + '\\\')">'
            '<script src="\'+lbU("' + b + '")+\'" crossorigin><\\/script>\')</script>\n'
            f'<script>window.{marca}||lbS("{b}",1)</script>\n'
            f'<script>window.{marca}||lbS("{b}",2)</script>')


ATUALIZA = ('<script>!function(w,d){function go(){try{if(Date.now()-(+localStorage.getItem("lbVerT")||0)<6e5)return;'
            'localStorage.setItem("lbVerT",Date.now())}catch(e){return}'
            'var U=["' + RAW + '","https://cdn.jsdelivr.net/gh/' + REPO + '@main/painel/versoes.json"];'
            '(function f(i){if(i>=U.length||!w.fetch)return;fetch(U[i],{cache:"no-cache"}).then(function(r){if(!r.ok)throw 0;return r.json()})'
            '.then(function(o){var a=w.lbV,k,l;if(!w.lbBom(o)||o.t<a.t)return;try{localStorage.setItem("lbVer",JSON.stringify(o))}catch(e){}'
            'for(k in o)if(k!="t"&&o[k]!==a[k]){l=d.createElement("link");l.rel="prefetch";l.href="https://cdn.jsdelivr.net/gh/' + REPO + '@"+o[k]+"/dist/"+k;'
            'l.crossOrigin="anonymous";d.head.appendChild(l)}}).catch(function(){f(i+1)})})(0)}'
            'function t(){setTimeout(function(){(w.requestIdleCallback||setTimeout)(go)},3e3)}'
            'd.readyState=="complete"?t():w.addEventListener("load",t)}(window,document)</script>')


def main():
    import json
    aviso = '<!-- LOJABIT Etapa 3: códigos de todas as páginas em arquivos com cache; versões em painel/versoes.json (atualiza sozinho). Fonte e instruções: github.com/' + REPO + ' -->'
    P = versoes()
    B = base(P)
    # o rod.js e o rod.css já começam a vir no cabeçalho (como o navegador fazia sozinho quando o endereço estava no HTML)
    pre = ('<script>document.write(\'<link rel="preload" as="style" href="\'+lbU("rod.css")+\'" crossorigin fetchpriority="low">'
           '<link rel="preload" as="script" href="\'+lbU("rod.js")+\'" crossorigin fetchpriority="low">\')</script>')
    cab = '\n'.join([FOTO, carga('cab.css', 'cab.js', 'lbE3c').replace('{BASE}', B), pre, aviso])
    rod = '\n'.join([carga('rod.css', 'rod.js', 'lbE3r').replace('{BASE}', B), ATUALIZA, aviso])
    os.makedirs(os.path.join(RAIZ, 'painel'), exist_ok=True)
    arquivos = [('cabecalho.html', cab), ('rodape.html', rod), ('versoes.json', json.dumps(P, indent=1))]
    comp = compartilhar()
    if comp:
        arquivos.append(('compartilhar.html', comp))
    for nome, txt in arquivos:
        open(os.path.join(RAIZ, 'painel', nome), 'w', encoding='utf-8').write(txt + '\n')
        print(f'painel/{nome}:\n{txt}\n')
    print('Publicar: commit de painel/versoes.json no main. O painel só precisa mudar se este carregador mudar de formato.')


if __name__ == '__main__':
    main()

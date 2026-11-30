<p align="center">
  <img src="banner.svg" alt="offline.ifro — Campus Vilhena" width="100%">
</p>

# AVA Offline

Cópia offline e estática do AVA (Moodle) da faculdade que foi criado com REA, para consultar o material das disciplinas **fora da rede do campus**,

> 🤖 **Aviso:** este repositório é atualizado \*_toda semana com a ajuda de REA_, que adiciona os conteúdos novos publicados dos no AVA. .

> 📌 **Atalho:** clone o repositório e abra o arquivo `Abrir AVA.html` no navegador.

---

## Sumário

- [Por que existe](#por-que-existe)
- [Como usar](#como-usar)
- [O que tem aqui](#o-que-tem-aqui)
- [Estrutura do repositório](#estrutura-do-repositório)
- [O que funciona e o que não funciona](#o-que-funciona-e-o-que-não-funciona)
- [Camada visual Fluent 2](#camada-visual-fluent-2)
- [Aviso sobre o conteúdo](#aviso-sobre-o-conteúdo)

---

## Por que existe

O AVA da instituição só abre **de dentro da rede do campus**. Em casa, ou em qualquer outro lugar, não dá para reler os conteúdos, baixar os PDFs ou revisar as aulas.

Este repositório guarda as páginas que eu acesso normalmente como aluno, salvas localmente, para que o material continue disponível quando o AVA oficial não está.

## Como usar

**1. Baixe o projeto**

```bash
git clone git@github.com:VitorBlan/AVA_offine.git
```

Ou, no GitHub, clique em **Code → Download ZIP** e extraia.

**2. Abra no navegador**

Dê dois cliques em **`Abrir AVA.html`**. Ele leva à página inicial offline, e de lá você navega pelas disciplinas como no site original.

Também dá para abrir uma disciplina direto pelo `index.html` dentro da pasta dela, por exemplo `BancoDeDadosII_offline/index.html`.

> Não precisa de servidor, internet nem instalar nada: são só arquivos HTML, CSS e imagens.

## O que tem aqui

| Disciplina                | Pasta                                                                  | Tamanho aprox. |
| ------------------------- | ---------------------------------------------------------------------- | -------------- |
| Banco de Dados II         | [`BancoDeDadosII_offline/`](BancoDeDadosII_offline/)                   | 34 MB          |
| Linguagens de Programação | [`LinguagensDeProgramacao_offline/`](LinguagensDeProgramacao_offline/) | 7 MB           |
| Redes de Computadores     | [`RedesDeComputadores_offline/`](RedesDeComputadores_offline/)         | 3 MB           |
| Engenharia de Software    | [`EngenhariaDeSoftware_offline/`](EngenhariaDeSoftware_offline/)       | 2 MB           |
| Fábrica de Software I     | [`FabricaDeSoftwareI_offline/`](FabricaDeSoftwareI_offline/)           | < 1 MB         |
| Sistemas Operacionais     | [`SistemasOperacionais_offline/`](SistemasOperacionais_offline/)       | < 1 MB         |

Em cada disciplina:

- `index.html`: página da disciplina, com seções e tópicos.
- `paginas/`: páginas internas (links, tarefas, fóruns, questionários), salvas como HTML.
- `arquivos/`: materiais para download (PDFs de slides, listas de exercícios, scripts `.sql`, bases `.json` etc.).
- `assets/`: imagens, estilos e fontes usados pelas páginas.

## Estrutura do repositório

```
AVA_offline/
├── Abrir AVA.html              # porta de entrada: redireciona para a página inicial
├── PaginaInicial_offline/      # página inicial do AVA
├── Painel_offline/             # painel (dashboard) do aluno
├── MeusCursos_offline/         # lista de disciplinas matriculadas
├── <Disciplina>_offline/       # uma pasta por disciplina (ver tabela acima)
├── _recursos_AVA/              # CSS, ícones, fontes e scripts compartilhados
│   └── tema_pirata.css         # tema visual pirata.ifro
├── banner.svg                  # banner do topo deste README
└── _make_logo.py               # script (Pillow) usado para gerar a logo
```

## O que funciona e o que não funciona

✅ **Funciona**

- Navegar entre a página inicial, o painel, os cursos e as disciplinas.
- Ler os conteúdos, abrir os links internos e baixar os arquivos das aulas.
- Abrir e fechar as seções das disciplinas. O JavaScript do Moodle, que depende do servidor, foi trocado por um script local (`assets/offline.js`).
- Temas claro e escuro após a aplicação automática da camada Fluent 2.

❌ **Não funciona** (precisa do servidor do Moodle)

- Login, notas e calendário.
- Enviar tarefas, responder questionários e postar em fóruns.
- Links que apontam para sites externos continuam precisando de internet.

## Camada visual Fluent 2

A [camada Fluent 2](fluent2/README.md) oferece temas claro e escuro. O GitHub Actions reaplica a personalização após as atualizações em `main`, quando habilitado e autorizado a publicar. A aplicação continua acessível offline pelo arquivo `Abrir AVA.html`.

## Aviso sobre o conteúdo

- Todo o conteúdo (textos, slides, listas, estrutura das páginas) **pertence à instituição de ensino e aos respectivos professores**. Este repositório só reorganiza esse material como cópia estática, **sem alterar o conteúdo e sem fins comerciais**.
- Esta cópia **não substitui o AVA oficial**. Serve apenas para consulta quando o acesso original não está disponível. Se a instituição oferecer acesso remoto oficial, prefira ele.
- Se você é autor de algum material aqui e quer que ele seja removido, abra uma _issue_ que eu removo.

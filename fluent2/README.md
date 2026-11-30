# Camada visual Fluent 2

A camada aplica temas claro e escuro à exportação estática do AVA. O botão de tema usa o ícone Dark Theme Regular de 24 px do [Microsoft Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons), distribuído sob a [licença MIT](FLUENT_ICONS_LICENSE.txt). O tema inicial segue a preferência do sistema. A escolha manual é salva quando o navegador permite armazenamento local e acompanha os links entre páginas da interface para funcionar também via `file://`.

## Publicação automática

Depois da incorporação em `main`, o GitHub Actions reaplica o tema após os pushes do REA. O workflow usa a revisão de `main` disponível no momento do checkout e publica um commit apenas quando há arquivos a atualizar. Uma publicação concorrente pode fazer o push do tema ser recusado. A execução seguinte parte da revisão atual.

O workflow também agenda uma tentativa diária às 16h17 UTC (12h17 em Rondônia). Pushes feitos com `GITHUB_TOKEN` não disparam um novo workflow de push. O agendamento é uma contingência sujeita a atrasos ou desativação pelo GitHub. Para repetir a automação sob demanda, use **Actions → Aplicar tema offline → Run workflow**, escolhendo `main`.

A exportação do REA chega ao GitHub antes do tema. Se a aplicação, a validação ou o push falhar, a exportação enviada pelo REA continua publicada e pode exibir páginas com o visual anterior, com estilos mistos ou sem recursos do tema. As verificações do workflow cobrem a integridade dos arquivos e a reaplicação do tema. A navegação offline é verificada em navegador durante a revisão.

### Requisitos da atualização

- GitHub Actions habilitado no upstream e permissão para o `GITHUB_TOKEN` publicar em `main`. A proteção da branch e as regras do repositório podem impedir esse push.
- O REA deve partir da revisão atual de `main`, incorporar os commits automáticos à sua cópia de trabalho e preservar `fluent2/` e `.github/workflows/fluent2.yml`. Se remover o workflow, as próximas atualizações deixam de dispará-lo. Se remover a camada, a transformação falha.
- A exportação precisa manter `Abrir AVA.html`, as três páginas principais e a estrutura de diretórios `*_offline`. O script trata os índices, as páginas Moodle na raiz dessas pastas e os HTMLs em `paginas/`. Páginas autônomas como o livro local, anexos, imagens e scripts offline são preservados. Os recursos gerados em `_recursos_AVA/fluent2/` podem ser recriados.

Atividades identificadas pelo ID Moodle ou pelo prefixo `assign_` exibem as instruções, os prazos reconhecidos e os materiais. A transformação retira controles, registros de entrega e feedback. Estruturas de entrega desconhecidas interrompem a atualização automática do tema.

## Recuperação

1. Desative **Aplicar tema offline** em **Actions** e cancele uma execução em andamento, se houver.
2. Identifique o commit automático problemático. Reverta-o em uma cópia atualizada de `main` com `git revert <sha>` e publique pela rotina habitual. Se houver conflito com uma atualização do REA, preserve o conteúdo mais recente e reverta apenas o efeito visual.
3. Para voltar integralmente à aparência anterior após várias aplicações, publique uma exportação bruta completa com o tema anterior do REA e mantenha o workflow desativado. Continue usando a rotina habitual de atualização.
4. Como alternativa de recuperação do Fluent 2, execute `python3 fluent2/aplicar.py /caminho/exportacao-rea /caminho/ava-publicavel` a partir do checkout da camada. Use um destino novo, fora da origem, com diretório pai existente. Abra `Abrir AVA.html` no resultado e valide a navegação e os materiais com a rede desativada antes de publicar.

## Evidências

Capturas produzidas no Brave a partir de páginas fictícias.

- [Tema claro em desktop](evidencias/claro-desktop.png)
- [Tema escuro em tela móvel e atividade para consulta](evidencias/escuro-movel.png)

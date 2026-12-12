<!-- quem alimenta: o /setup semeia na entrevista; o /atualizar acrescenta quando algo passa a estar hospedado. Lido quando a sessão precisa saber onde algo está (mapa). -->
# Infra

> Onde as coisas estão hospedadas. Sem chave, sem senha.

| o quê | onde mora (serviço) | endereço | quem acessa e como | observações |
|---|---|---|---|---|
| domínio | Registro.br | tkfilme.com.br | Talyta | registrado; nameservers já na Cloudflare (ruben e eloise, conferido em 2026-12-12); **site no ar em https://tkfilme.com.br desde 2026-12-12**. Enviado em 2026-12-12 no projeto `black-frog-db5f` (Cloudflare Workers, https://black-frog-db5f.tkfilmesmobile.workers.dev). Atualiza por zip em New deployment (`tk-filmes/bio/publicar.py` monta) |
| email | Gmail | tkfilmesmobile@gmail.com | Talyta | |
| Instagram | Instagram | @tk.filmes (era @tkfilmesmobile até 2026-09-29) | Talyta | token no `.env` como `TK_FILMES` |
| arquivos de clientes | Google Drive | conta tkfilmesmobile | Talyta | vídeos, fotos e entregas pesadas ficam aqui, não no git |

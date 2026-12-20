# Publicar o app na internet — gratuito

Arquitetura escolhida (custo zero):

```
 Celular / PC da equipe ──► Streamlit Community Cloud ──► lê/grava ──► Repositório GitHub PRIVADO de dados
                              (roda o app: app.py)                      (banco_desgaste.json + histórico)
                                     ▲
                                     └── atualiza sozinho a cada alteração no repositório de código
```

**Por que assim?**

- **Streamlit Community Cloud** é gratuito e publica direto do GitHub: qualquer alteração no código vai ao ar em
  segundos, sem servidor para manter.
- O disco do Streamlit Cloud é **temporário** (zera quando o app reinicia). Por isso os dados ficam num **repositório
  GitHub privado**: gratuito, permanente e com histórico de cada alteração (quem, quando, o quê) — dá para desfazer
  qualquer erro.
- Código e dados separados: você pode compartilhar o código com quem quiser sem expor as medições.

> **Sobre "ficar sempre no ar":** no plano gratuito o app **hiberna após ~12 horas sem visitas**. Na próxima visita
> aparece o botão *"Yes, get this app back up!"* e ele volta em cerca de 1 minuto. **Nenhum dado se perde**
> (estão no GitHub). Com uso diário pela equipe, ele praticamente não hiberna.

---

## Passo 1 — Repositório de dados (privado)

1. No GitHub, clique em **New repository**.
2. Nome: `DesgasteDeAtivos-dados` · Visibilidade: **Private** · marque **Add a README file** · **Create repository**.

## Passo 2 — Token de acesso (só para esse repositório)

1. GitHub → foto do perfil → **Settings** → **Developer settings** → **Personal access tokens** →
   **Fine-grained tokens** → **Generate new token**.
2. **Token name:** `app-desgaste` · **Expiration:** a maior disponível (anote a data para renovar).
3. **Repository access:** *Only select repositories* → `DesgasteDeAtivos-dados`.
4. **Permissions → Repository permissions → Contents:** *Read and write*.
5. **Generate token** e copie o valor (`github_pat_...`). Ele só aparece uma vez.

> 🔒 Nunca coloque o token no código nem em arquivos do repositório. Ele vai apenas nos *Secrets* do Streamlit.

## Passo 3 — Publicar no Streamlit Community Cloud

1. Acesse **https://share.streamlit.io** e entre com sua conta do GitHub (autorize o acesso).
2. **Create app** → *Deploy a public app from GitHub* (ou do repositório privado, se o código for privado).
3. Preencha:
   - **Repository:** `Giovannimeireles/DesgasteDeAtivos`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** escolha algo fácil, ex.: `desgaste-ativos` → `https://desgaste-ativos.streamlit.app`
4. **Advanced settings:**
   - **Python version:** 3.12
   - **Secrets:** cole (trocando o token):
     ```toml
     [armazenamento]
     tipo = "github"
     token = "github_pat_COLE_SEU_TOKEN_AQUI"
     repositorio = "Giovannimeireles/DesgasteDeAtivos-dados"
     branch = "main"
     arquivo = "banco_desgaste.json"
     ```
5. **Deploy**. Em 2–3 minutos o app está no ar.
6. Confira em **Dados e backup**: deve aparecer *"Dados salvos com segurança em GitHub (...)"*.

## Passo 4 — Compartilhar com os gestores

- **O app:** envie o link `https://SEU-APP.streamlit.app`.
  - Se o repositório de código for **público**, qualquer pessoa com o link acessa.
  - Se for **privado**, o app também fica privado: em *Share* (canto superior direito do app) convide os
    gestores pelo e-mail.
- **O código:** no GitHub, `DesgasteDeAtivos` → **Settings → Collaborators → Add people**. Com permissão de escrita,
  eles podem editar o código (até pelo navegador, no ícone de lápis) e o app se atualiza sozinho.
- **Os dados:** faça o mesmo no repositório `DesgasteDeAtivos-dados` para quem precisar ver o histórico bruto.

> 💼 Antes de colocar dados reais da unidade, vale confirmar com o gestor/TI se a política da empresa permite usar
> GitHub e Streamlit Cloud para esse tipo de informação. Se não permitir, o mesmo app roda num servidor interno
> (`streamlit run app.py`), salvando em arquivo local — nenhuma mudança de código é necessária.

---

## Manutenção do dia a dia

| Situação | O que fazer |
|---|---|
| App "dormindo" | Clique em *Yes, get this app back up!* e aguarde ~1 min |
| Token expirou (erro 401 ao salvar) | Gere novo token (Passo 2) e atualize em *Settings → Secrets* do app |
| Alguém apagou algo por engano | GitHub → `DesgasteDeAtivos-dados` → `banco_desgaste.json` → *History* → recupere a versão anterior |
| Quer backup fora do GitHub | *Dados e backup* → *Backup completo (.json)* ou *Tudo em Excel* |
| Mudou o código | Faça commit no `main`: o Streamlit Cloud reinstala e reinicia sozinho |

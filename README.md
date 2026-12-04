# Clínica Saúde Integrada — atendimento multiagente

Projeto acadêmico em Python com Google Agent Development Kit (ADK) e Gemini. Não é um sistema clínico real.

## Arquitetura

Paciente → recepcao (triagem, segurança, intenção) → gestao_agenda (operações de agenda) → funções Python → memória local. Os agentes compartilham `ToolContext.state` para nome, convênio e especialidade. O ADK registra as funções fornecidas em `tools` e realiza a transferência entre agentes. Um callback de segurança verifica termos de alerta antes de cada agente; as instruções também orientam a identificação contextual de emergências. O filtro textual é conservador e pode produzir falsos positivos ou negativos.

## Execução

Requer Python 3.10+ (recomendado 3.11), internet e uma chave Gemini válida, obtida em https://aistudio.google.com/apikey.

Na pasta que contém este README:

```bash
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`  
Linux/macOS: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
```

Copie `clinica/.env.example` para `clinica/.env` e substitua o valor de GOOGLE_API_KEY pela sua chave. Não publique esse arquivo.

```bash
adk run clinica
```

Alternativamente, execute `adk web` na raiz, abra o endereço informado no terminal e selecione `clinica`.

## Ferramentas

- `consultar_especialistas`: filtra especialidade e convênio e retorna horários livres.
- `agendar_consulta`: valida médico, convênio e horário; impede duplicidade com lock e retorna protocolo ou alternativa.
- `cancelar_consulta`: remove a reserva e libera o horário.
- `guardar_contexto` e `ler_contexto`: memória de sessão compartilhada.

## Dados simulados

Médicos fictícios; horários nos próximos cinco dias, às 09h, 10h e 14h. Convênios: Unimed, IPASGO e Particular (conforme médico). Reservas em memória, perdidas ao reiniciar. Remarcação cria a nova reserva antes de cancelar a anterior; não é uma transação atômica. Não há autenticação real, validação clínica, armazenamento seguro ou integração com prontuários. Não use dados reais de pacientes.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes locais verificam as ferramentas sem consumir API. A execução conversacional depende da chave e do modelo disponíveis. Consulte `logs_exemplo.md` para roteiros ilustrativos, não transcrições de execução real.

## Publicação opcional no GitHub

Crie um repositório vazio e execute na raiz:

```bash
git init
git add .
git commit -m "Implementa atendimento multiagente"
git branch -M main
git remote add origin URL_DO_SEU_REPOSITORIO
git push -u origin main
```

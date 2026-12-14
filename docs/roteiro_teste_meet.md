# Roteiro para o teste no Meet

Reunião fictícia sobre este próprio projeto. Fale em tom natural, não leia tabela.

**Participantes (fictícios):** Carlos, Mariana e Felipe.

## Decisões para falar
- Vamos usar o Gemini como IA do agente.
- A apresentação final será no dia 09/12 para toda a EJ.

## Tarefas

| Tarefa | Quem fala o nome? | Quem fala o prazo? | O que o agente deve fazer |
|---|---|---|---|
| Carlos termina o README até quarta | sim | sim | tarefa completa |
| Mariana monta os slides da apresentação até sexta | sim | sim | tarefa completa |
| Felipe testa o agente com transcrições reais até terça | sim | sim | tarefa completa |
| Escrever o roteiro do que o agente resolve | **não** | sim (até segunda) | perguntar o responsável |
| Revisar o código no GitHub | sim (Mariana) | **não** | perguntar o prazo |
| Gravar um vídeo de demonstração | **não** | **não** | perguntar os dois |

## Exemplo de fala
> "Pessoal, fechado, vamos usar o Gemini no agente. A apresentação final é dia 9 de dezembro. O Carlos termina o README até quarta, a Mariana monta os slides até sexta e o Felipe testa com transcrições reais até terça. Alguém precisa escrever o roteiro do que o agente resolve, isso tem que sair até segunda. A Mariana também revisa o código no GitHub. E a gente precisa gravar um vídeo de demonstração."

## Esperado
- 2 decisões.
- 6 tarefas, das quais 3 ficam pendentes (as 3 últimas da tabela).
- O agente pergunta só o que falta e salva depois das respostas.

## Como rodar
1. Ative a transcrição no Meet e conduza a reunião.
2. Baixe o Doc da transcrição como `.docx` e coloque em `transcricoes/`.
3. `python main.py transcricoes/<arquivo>.docx`

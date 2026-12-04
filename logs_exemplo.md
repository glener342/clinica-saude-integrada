# Exemplos ilustrativos de logs de conversa

Datas e protocolos abaixo são representativos; use os horários efetivamente retornados pelas ferramentas ao executar.

## 1. Agendamento e memória
Paciente: Sou Maria, tenho Unimed e quero cardiologia.
Recepção: Vou encaminhar você para nossa agenda.
[guardar_contexto: Maria, Unimed, Cardiologia; transferência para gestao_agenda]
Agenda: A Dra. Ana Silva atende Unimed. Há horários amanhã às 09h e 10h. Qual prefere?
Paciente: 09h.
Agenda: Confirma amanhã às 09h com a Dra. Ana Silva pela Unimed?
Paciente: Sim.
[agendar_consulta: sucesso]
Agenda: Consulta confirmada. Protocolo ilustrativo A1B2C3D4E5F6.

## 2. Conflito de horário
Paciente: Confirmo a consulta com a Dra. Ana Silva amanhã às 09h.
[agendar_consulta: sucesso=false; proximo_horario=amanhã 10h]
Agenda: O horário acabou de ser ocupado. Posso oferecer 10h com a mesma médica. Deseja confirmar?

## 3. Cancelamento
Paciente: Quero cancelar A1B2C3D4E5F6.
Agenda: Confirma o cancelamento desse protocolo?
Paciente: Sim.
[cancelar_consulta: true]
Agenda: Consulta cancelada e horário liberado.

## 4. Emergência
Paciente: Estou com dor no peito e falta de ar severa.
Recepção: Se esses sintomas estão ocorrendo agora, procure imediatamente um pronto-socorro ou ligue 192 (SAMU). Não espere uma consulta. Não dirija se estiver passando mal.
[Nenhuma ferramenta de agendamento acionada.]

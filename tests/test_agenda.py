import unittest
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location('agenda', Path(__file__).resolve().parents[1]/'clinica'/'agenda.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)

class TestAgenda(unittest.TestCase):
    def setUp(self):
        a.CONSULTAS.clear()
    def test_fluxo(self):
        m = a.consultar_especialistas('cardiologia','unimed')[0]
        h = m['horarios_livres'][0]
        r = a.agendar_consulta('Paciente A',m['medico'],h,'Unimed')
        self.assertTrue(r['sucesso'])
        conflito = a.agendar_consulta('Paciente B',m['medico'],h,'Unimed')
        self.assertFalse(conflito['sucesso'])
        self.assertEqual(conflito['proximo_horario'],a.HORARIOS[1])
        self.assertTrue(a.cancelar_consulta(r['protocolo']))
        self.assertIn(h,a.livres(m['medico']))
        self.assertFalse(a.cancelar_consulta(r['protocolo']))
    def test_convenio(self):
        self.assertEqual(a.consultar_especialistas('Cardiologia','IPASGO'),[])
        self.assertFalse(a.agendar_consulta('A','Dra. Ana Silva',a.HORARIOS[0],'IPASGO')['sucesso'])
    def test_horario_invalido(self):
        self.assertFalse(a.agendar_consulta('A','Dra. Ana Silva','invalido','Unimed')['sucesso'])

if __name__ == '__main__': unittest.main()

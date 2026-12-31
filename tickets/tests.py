from datetime import timedelta

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import TicketSoporte


class TicketAPITests(APITestCase):
    def setUp(self):
        self.ticket = TicketSoporte.objects.create(
            titulo='No carga el login',
            descripcion='Error 500 al ingresar',
        )
        self.lista = reverse('ticket-list')
        self.detalle = reverse('ticket-detail', args=[self.ticket.pk])

    def test_lista_del_mas_nuevo_al_mas_antiguo(self):
        nuevo = TicketSoporte.objects.create(titulo='Impresora', descripcion='No imprime')
        TicketSoporte.objects.filter(pk=nuevo.pk).update(
            fecha_creacion=self.ticket.fecha_creacion + timedelta(minutes=1),
        )

        respuesta = self.client.get(self.lista)

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual([t['id'] for t in respuesta.data], [nuevo.pk, self.ticket.pk])

    def test_crea_ticket_en_estado_pendiente(self):
        datos = {'titulo': 'Sin red', 'descripcion': 'El equipo no se conecta'}

        respuesta = self.client.post(self.lista, datos, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(respuesta.data['estado'], 'PENDIENTE')
        self.assertTrue(TicketSoporte.objects.filter(titulo='Sin red').exists())

    def test_rechaza_ticket_sin_campos_obligatorios(self):
        respuesta = self.client.post(self.lista, {}, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(set(respuesta.data), {'titulo', 'descripcion'})
        self.assertEqual(TicketSoporte.objects.count(), 1)

    def test_rechaza_titulo_de_mas_de_150_caracteres(self):
        datos = {'titulo': 'a' * 151, 'descripcion': 'Texto'}

        respuesta = self.client.post(self.lista, datos, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('titulo', respuesta.data)

    def test_muestra_un_ticket(self):
        respuesta = self.client.get(self.detalle)

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual(respuesta.data['titulo'], 'No carga el login')

    def test_reemplaza_un_ticket(self):
        datos = {'titulo': 'Login resuelto', 'descripcion': 'Listo', 'estado': 'RESUELTO'}

        respuesta = self.client.put(self.detalle, datos, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.titulo, 'Login resuelto')
        self.assertEqual(self.ticket.descripcion, 'Listo')
        self.assertEqual(self.ticket.estado, 'RESUELTO')

    def test_cambia_solo_el_estado(self):
        respuesta = self.client.patch(self.detalle, {'estado': 'EN_PROCESO'}, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.estado, 'EN_PROCESO')
        self.assertEqual(self.ticket.titulo, 'No carga el login')

    def test_rechaza_estado_desconocido(self):
        respuesta = self.client.patch(self.detalle, {'estado': 'OTRO'}, format='json')

        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.estado, 'PENDIENTE')

    def test_elimina_un_ticket(self):
        respuesta = self.client.delete(self.detalle)

        self.assertEqual(respuesta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(TicketSoporte.objects.exists())

    def test_ticket_inexistente_responde_404(self):
        respuesta = self.client.get(reverse('ticket-detail', args=[9999]))

        self.assertEqual(respuesta.status_code, status.HTTP_404_NOT_FOUND)

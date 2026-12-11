import re

import frappe
from frappe.model.document import Document
from frappe.utils import flt, get_datetime, now_datetime


WARRANTY = "Reingreso por garantía"
STATES = {
    "Diagnóstico": "En diagnóstico",
    "Cotización": "En espera de autorización",
    "Autorización": "Autorizado",
    "Trabajo realizado": "En servicio",
    "Pruebas": "En pruebas",
    "Salida": "Entregado",
}
EVENT_FIELDS = (
    "tipo_evento",
    "responsable",
    "descripcion_cliente",
    "nota_interna",
    "cobro_cliente",
    "contador_actualizado",
    "recibido_por",
    "accesorios_devueltos",
)


class COPIEROrdendeServicio(Document):
    def validate(self):
        previous = self.get_doc_before_save()
        if previous and previous.estado == "Entregado":
            frappe.throw("La orden ya fue entregada. Para una garantía, abre un reingreso vinculado.")

        if not re.fullmatch(r"[0-9]{10}", (self.telefono or "").strip()):
            frappe.throw("El teléfono debe tener diez dígitos, sin espacios ni guiones.")
        self.telefono = self.telefono.strip()

        self.validate_warranty()
        self.validate_events(previous)

    def validate_warranty(self):
        if self.tipo_ingreso != WARRANTY:
            if self.orden_original or self.cobertura_garantia:
                frappe.throw("Elige Reingreso por garantía para vincular una orden original.")
            return

        if not self.orden_original or self.orden_original == self.name:
            frappe.throw("Selecciona la orden original que dio lugar a la garantía.")

        original = frappe.get_doc(self.doctype, self.orden_original)
        original.check_permission("read")
        if original.estado != "Entregado" or original.cliente != self.cliente:
            frappe.throw("La orden original debe estar entregada y pertenecer al mismo cliente.")

        original_serie = (original.numero_serie or "").strip().casefold()
        new_serie = (self.numero_serie or "").strip().casefold()
        if original_serie and new_serie != original_serie:
            frappe.throw("El número de serie debe coincidir con el de la orden original.")

        if not self.cobertura_garantia:
            self.cobertura_garantia = "Pendiente de revisión"

    def validate_events(self, previous):
        saved_rows = previous.eventos if previous else []
        self.estado = "Recibido"
        self.fecha_entrega = None

        if len(self.eventos) < len(saved_rows):
            frappe.throw("Los eventos guardados forman parte de la bitácora y no se pueden eliminar.")

        for index, event in enumerate(self.eventos):
            if self.estado == "Entregado":
                frappe.throw("La salida debe ser el último evento de la orden.")
            if index < len(saved_rows):
                self.check_saved_event(event, saved_rows[index])
            else:
                self.validate_new_event(event)

            self.estado = STATES.get(event.tipo_evento, self.estado)
            if event.tipo_evento == "Salida":
                self.fecha_entrega = event.fecha_evento

    def check_saved_event(self, event, saved):
        if event.name != saved.name or get_datetime(event.fecha_evento) != get_datetime(saved.fecha_evento):
            frappe.throw("Los eventos guardados deben conservar su fecha y orden originales.")
        for fieldname in EVENT_FIELDS:
            if (event.get(fieldname) or "") != (saved.get(fieldname) or ""):
                frappe.throw("Registra una actualización para corregir un evento anterior.")

    def validate_new_event(self, event):
        if not ((event.descripcion_cliente or "").strip() or (event.nota_interna or "").strip()):
            frappe.throw(f"Evento {event.idx}: escribe una descripción o una nota interna.")
        if flt(event.cobro_cliente) < 0:
            frappe.throw(f"Evento {event.idx}: el cobro al cliente no puede ser negativo.")
        if event.tipo_evento == "Salida":
            if not (event.recibido_por or "").strip():
                frappe.throw("Indica quién recibe el equipo.")
            if not (event.descripcion_cliente or "").strip():
                frappe.throw("Describe para el cliente el resultado del servicio.")
        event.fecha_evento = now_datetime()
        event.responsable = frappe.session.user

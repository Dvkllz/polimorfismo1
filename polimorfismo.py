from abc import ABC, abstractmethod
from datetime import datetime


class IMedioEnvio(ABC):
    @abstractmethod
    def enviar(self, destinatario: str, mensaje: str) -> bool:
        pass

class CorreoElectronico(IMedioEnvio):
    def enviar(self, destinatario: str, mensaje: str) -> bool:
        # Aquí iría la lógica de SMTP
        print(f"[EMAIL] Enviando a {destinatario} -> {mensaje}")
        return True

class SMS(IMedioEnvio):
    def enviar(self, destinatario: str, mensaje: str) -> bool:
        # Aquí iría la integración con Twilio/AWS SNS
        print(f"[SMS] Enviando a {destinatario} -> {mensaje}")
        return True


class Notificacion(ABC):
    def __init__(self, codigo: str, destinatario: str, medio: IMedioEnvio):
        self.codigo = codigo
        self.destinatario = destinatario
        self.mensaje = ""
        self.fecha_envio = None
        self.estado = "Pendiente"
        # Composición: Inyectamos el comportamiento de envío (Bridge/Strategy)
        self.medio = medio

    @abstractmethod
    def preparar_mensaje(self):
        """Metodo que cada subclase debe implementar para armar su mensaje."""
        pass

    def ejecutar_envio(self):
        self.preparar_mensaje()
        
        # Delegamos el envío a la abstracción del medio
        exito = self.medio.enviar(self.destinatario, self.mensaje)
        
        self.fecha_envio = datetime.now()
        self.estado = "Enviado" if exito else "Fallido"
        print(f"Estado de Notificación {self.codigo}: {self.estado} a las {self.fecha_envio}\n")


class NotificacionCalificacion(Notificacion):
    def __init__(self, codigo: str, destinatario: str, medio: IMedioEnvio, materia: str, nota: float):
        super().__init__(codigo, destinatario, medio)
        self.materia = materia
        self.nota = nota

    def preparar_mensaje(self):
        # Lógica de negocio específica para calificaciones
        self.mensaje = f"Tus calificaciones de {self.materia} ya están publicadas. Nota final: {self.nota}."

class NotificacionPago(Notificacion):
    def __init__(self, codigo: str, destinatario: str, medio: IMedioEnvio, monto: float):
        super().__init__(codigo, destinatario, medio)
        self.monto = monto

    def preparar_mensaje(self):
        self.mensaje = f"Aviso: Tienes un saldo pendiente de matrícula por ${self.monto}. Por favor, paga pronto."


if __name__ == "__main__":
    # Instanciamos los medios de envío disponibles
    email_sender = CorreoElectronico()
    sms_sender = SMS()

    # Creamos notificaciones inyectando el medio deseado
    notif_1 = NotificacionCalificacion(
        codigo="NOT-001", 
        destinatario="estudiante@universidad.edu", 
        medio=email_sender, 
        materia="Cálculo Diferencial", 
        nota=4.5
    )
    
    notif_2 = NotificacionPago(
        codigo="NOT-002", 
        destinatario="+573001234567", 
        medio=sms_sender, 
        monto=1500.00
    )

    # El sistema ejecuta el envío sin importar el tipo ni el medio
    notif_1.ejecutar_envio()
    notif_2.ejecutar_envio()
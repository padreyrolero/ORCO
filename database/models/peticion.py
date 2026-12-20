from extensions import db


class Peticion(db.Model):
    """Lo que un jugador pide desde el móvil y el máster tiene que aceptar: curarse o cambiar un campo de su ficha."""
    __tablename__ = "peticiones"

    id = db.Column(db.Integer, primary_key=True)
    mundo = db.Column(db.String(200), nullable=True, index=True)
    char_id = db.Column(db.Integer, nullable=False)
    quien = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)            # «cura» o «campo»
    clave = db.Column(db.String(100), nullable=True)           # campo de la ficha (tipo «campo»)
    etiqueta = db.Column(db.String(200), nullable=True)
    antes = db.Column(db.Text, nullable=True)
    nuevo = db.Column(db.Text, nullable=True)                  # valor pedido, o los PG que quiere curar
    estado = db.Column(db.String(20), default="pendiente", nullable=False)   # pendiente / aceptada / rechazada
    time_created = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    def to_dict(self):
        return {"id": self.id, "char_id": self.char_id, "quien": self.quien, "tipo": self.tipo, "clave": self.clave,
                "etiqueta": self.etiqueta, "antes": self.antes, "nuevo": self.nuevo, "estado": self.estado}

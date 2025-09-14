from django.db import models

# Create your models here.
# -------------------
# Usuarios
# -------------------
class Usuario(models.Model):
    id_usuario = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    cedula = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    contraseña = models.CharField(max_length=128)  # almacenar hashed
    rol = models.CharField(max_length=50)          # ejemplo: admin, pasajero
    estado = models.BooleanField(default=True)    # True = activo, False = inactivo

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


# -------------------
# Cooperativa
# -------------------
class Cooperativa(models.Model):
    id_coop = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    ruc = models.CharField(max_length=20, unique=True)
    direccion = models.CharField(max_length=255)
    telefono = models.CharField(max_length=20)
    logo = models.ImageField(upload_to="logos/")
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


# -------------------
# Bus
# -------------------
class Bus(models.Model):
    id_bus = models.BigAutoField(primary_key=True)
    id_coop = models.ForeignKey(Cooperativa, on_delete=models.CASCADE, related_name="buses")
    placa = models.CharField(max_length=20, unique=True)
    numero_interno = models.CharField(max_length=20)
    chasis = models.CharField(max_length=50)
    carroceria = models.CharField(max_length=50)
    marca = models.CharField(max_length=50)
    foto = models.ImageField(upload_to="buses/")
    config_asientos = models.JSONField()  # ejemplo: {"filas": 10, "columnas": 4}
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.placa


# -------------------
# Asiento
# -------------------
class Asiento(models.Model):
    id_asiento = models.BigAutoField(primary_key=True)
    id_bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name="asientos")
    numero = models.CharField(max_length=10)
    tipo = models.CharField(max_length=20)  # ejemplo: normal, vip
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.numero} ({self.id_bus.placa})"


# -------------------
# Frecuencia
# -------------------
class Frecuencia(models.Model):
    id_frecuencia = models.BigAutoField(primary_key=True)
    id_coop = models.ForeignKey(Cooperativa, on_delete=models.CASCADE, related_name="frecuencias")
    ciudad_origen = models.CharField(max_length=100)
    ciudad_destino = models.CharField(max_length=100)
    hora_salida = models.TimeField()
    estado = models.BooleanField(default=True)
    resolucion_ant = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return f"{self.ciudad_origen} -> {self.ciudad_destino}"


# -------------------
# Parada
# -------------------
class Parada(models.Model):
    id_parada = models.BigAutoField(primary_key=True)
    id_frecuencia = models.ForeignKey(Frecuencia, on_delete=models.CASCADE, related_name="paradas")
    ciudad = models.CharField(max_length=100)
    orden = models.PositiveIntegerField()

    class Meta:
        ordering = ["orden"]

    def __str__(self):
        return f"{self.ciudad} (Frecuencia {self.id_frecuencia.id_frecuencia})"


# -------------------
# HojaRuta
# -------------------
class HojaRuta(models.Model):
    id_hoja = models.BigAutoField(primary_key=True)
    id_frecuencia = models.ForeignKey(Frecuencia, on_delete=models.CASCADE, related_name="hojas_ruta")
    id_bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name="hojas_ruta")
    fecha = models.DateField()
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"Hoja {self.id_hoja} - {self.id_bus.placa}"


# -------------------
# Boleto
# -------------------
class Boleto(models.Model):
    id_boleto = models.BigAutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="boletos")
    id_hoja = models.ForeignKey(HojaRuta, on_delete=models.CASCADE, related_name="boletos")
    id_asiento = models.ForeignKey(Asiento, on_delete=models.CASCADE, related_name="boletos")
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tipo_pasajero = models.CharField(max_length=50)  # ejemplo: adulto, niño, senior
    codigo_qr = models.TextField()
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"Boleto {self.id_boleto} - {self.id_usuario.nombre}"


# -------------------
# Pago
# -------------------
class Pago(models.Model):
    id_pago = models.BigAutoField(primary_key=True)
    id_boleto = models.ForeignKey(Boleto, on_delete=models.CASCADE, related_name="pagos")
    metodo = models.CharField(max_length=50)       # ejemplo: tarjeta, efectivo
    referencia = models.CharField(max_length=100)  # número de transacción
    comprobante = models.FileField(upload_to="comprobantes/")
    estado = models.BooleanField(default=True)
    fecha_pago = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pago {self.id_pago} - Boleto {self.id_boleto.id_boleto}"


# -------------------
# Notificacion
# -------------------
class Notificacion(models.Model):
    id_notif = models.BigAutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="notificaciones")
    mensaje = models.TextField()
    tipo = models.CharField(max_length=50)  # info, alerta, promo, etc.
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"Notif {self.id_notif} - {self.id_usuario.nombre}"
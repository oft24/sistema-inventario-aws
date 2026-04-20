# Sistema de Gestión de Inventario

**Equipo:** [Nombres completos]  
**Dominio:** Gestión de Inventario  
**Fecha:** Abril 2026  

---

## ¿Qué problema resuelve?

Las empresas necesitan controlar el flujo de mercancía en tiempo real. Este sistema permite registrar productos, gestionar movimientos de inventario (entradas y salidas) y recibir alertas automáticas cuando el stock cae por debajo del mínimo configurado. El backend está desplegado en AWS EC2 con base de datos en RDS MySQL, empaquetado en Docker.

---

## Estructura de la Base de Datos

| Tabla        | Descripción                                      | Relación                        |
|--------------|--------------------------------------------------|---------------------------------|
| `productos`  | Catálogo de productos con stock actual y precio  | Referenciada por movimientos y alertas |
| `movimientos`| Historial de entradas y salidas de inventario    | FK → productos.id               |
| `alertas`    | Alertas automáticas generadas por stock bajo     | FK → productos.id               |

---

## Rutas de la API

| Método | Ruta           | Qué hace                                         |
|--------|----------------|--------------------------------------------------|
| GET    | `/`            | Interfaz principal HTML                          |
| POST   | `/productos`   | Registra un nuevo producto en el inventario      |
| GET    | `/productos`   | Lista todos los productos registrados            |
| POST   | `/movimientos` | Registra una entrada o salida de inventario      |
| GET    | `/stock`       | Consulta el stock actual con estado OK/BAJO      |
| GET    | `/bajo-stock`  | Lista productos por debajo del stock mínimo      |

---

## ¿Cuál es la tarea pesada y por qué bloquea el sistema?

La tarea pesada está en la ruta `POST /movimientos` cuando el tipo de movimiento es una **salida**. En ese momento el código ejecuta `time.sleep(5)`, simulando un proceso intensivo como la generación de un reporte de reposición, cálculo de lotes o notificación a proveedores.

El problema es que Flask en modo desarrollo corre con un solo hilo. Cuando un usuario registra una salida, el servidor queda bloqueado durante 5 segundos y cualquier otra petición que llegue en ese tiempo tendrá que esperar. Con múltiples usuarios simultáneos esto se convierte en un cuello de botella, ya que las solicitudes se encolan y el tiempo de respuesta crece linealmente.

---

## Cómo levantar el proyecto

```bash
# 1. Clonar el repositorio
git clone https://github.com/oft24/sistema-inventario-aws.git

# 2. Crear las tablas en RDS
mysql -h ENDPOINT_RDS -u admin -p < schema.sql

# 3. Construir la imagen
docker build -t inventario-app .

# 4. Correr el contenedor
docker run -d -p 5000:5000 \
  -e DB_HOST=ENDPOINT_RDS \
  -e DB_USER=admin \
  -e DB_PASSWORD=PASSWORD \
  -e DB_NAME=inventario \
  inventario-app

# 5. Abrir en navegador
http://IP_EC2:5000
```

# Sistema de Gestión de Inventario

## Integrantes
- [Nombre Integrante 1]
- [Nombre Integrante 2]
- [Nombre Integrante 3]

## Dominio
Gestión de inventario de productos con control de entradas, salidas y alertas de bajo stock.

## Descripción del problema
Las empresas necesitan controlar el flujo de mercancía en tiempo real. Este sistema permite registrar productos, gestionar movimientos de inventario y recibir alertas automáticas cuando el stock cae por debajo del mínimo configurado. El backend está desplegado en AWS EC2 con base de datos en RDS MySQL, empaquetado en Docker.

---

## Tablas de base de datos

| Tabla        | Descripción                                              |
|--------------|----------------------------------------------------------|
| `productos`  | Catálogo de productos con stock actual y precio          |
| `movimientos`| Historial de entradas y salidas de inventario            |
| `alertas`    | Alertas automáticas generadas por stock bajo             |

### Relaciones
- `movimientos.producto_id` → `productos.id` (FK)
- `alertas.producto_id` → `productos.id` (FK)

---

## Rutas API

| Método | Ruta           | Descripción                                      |
|--------|----------------|--------------------------------------------------|
| GET    | `/`            | Interfaz HTML principal                          |
| GET    | `/productos`   | Lista todos los productos                        |
| POST   | `/productos`   | Registra un nuevo producto                       |
| POST   | `/movimientos` | Registra entrada o salida de inventario          |
| GET    | `/stock`       | Consulta stock actual con estado (OK / BAJO)     |
| GET    | `/bajo-stock`  | Lista productos con stock por debajo del mínimo  |

---

## Tarea pesada (time.sleep)

Cuando se registra una **salida** de inventario, el sistema ejecuta `time.sleep(5)` para simular un proceso intensivo (por ejemplo: generación de reportes, cálculo de lotes, notificaciones externas). Esto demuestra el manejo de operaciones de larga duración en el backend.

---

## Comandos para correr el proyecto

### 1. Construir la imagen Docker
```bash
docker build -t inventario-app .
```

### 2. Ejecutar el contenedor con variables de entorno
```bash
docker run -d \
  -p 5000:5000 \
  -e DB_HOST=<tu-endpoint-rds> \
  -e DB_USER=<usuario> \
  -e DB_PASSWORD=<contraseña> \
  -e DB_NAME=inventario \
  -e DB_PORT=3306 \
  --name inventario \
  inventario-app
```

### 3. Aplicar el schema en RDS
```bash
mysql -h <tu-endpoint-rds> -u <usuario> -p < schema.sql
```

### 4. Acceder a la interfaz
```
http://<ip-ec2>:5000
```

---

## Evidencias requeridas

| Archivo                        | Descripción                                              |
|--------------------------------|----------------------------------------------------------|
| `01_rds_tablas.png`            | Captura de las tablas creadas en RDS (MySQL Workbench)   |
| `02_docker_build.png`          | Salida del comando `docker build`                        |
| `03_contenedor_corriendo.png`  | Salida de `docker ps` con el contenedor activo           |
| `04_interfaz_navegador.png`    | Captura de la interfaz HTML en el navegador              |
| `05_registro_exitoso.png`      | Respuesta JSON al registrar un producto o movimiento     |
| `06_consulta_datos.png`        | Respuesta JSON de `/stock` o `/productos`                |
| `07_tarea_pesada.png`          | Evidencia del delay de 5 seg al registrar una salida     |

---

## Decisiones técnicas

- **Flask**: framework minimalista, ideal para APIs REST pequeñas sin overhead.
- **mysql-connector-python**: driver oficial de MySQL, sin dependencias extra (no usa ORM para mantener el control total del SQL).
- **Variables de entorno**: las credenciales nunca se hardcodean; se inyectan al contenedor en tiempo de ejecución.
- **`finally` en cada ruta**: garantiza el cierre de conexión aunque ocurra un error.
- **Consultas con `%s`**: previenen inyección SQL al separar datos de la instrucción SQL.
- **Docker slim**: imagen base `python:3.11-slim` reduce el tamaño final del contenedor.

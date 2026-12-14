
# Examen Final Docker

## Datos generales

- Universidad: UTH
- Asignatura: Arquitectura de Computadoras
- Estudiante: José Alfredo Mejía Granados
- Número de cuenta: 202510060768
- Modalidad: Individual
- Fecha: 14/12/2026

## Descripción del proyecto

El proyecto implementa una aplicación segmentada, escalable y monitoreada mediante Docker Compose. Nginx distribuye las solicitudes entre tres réplicas de una API Flask, que utiliza Redis para almacenar un contador compartido de visitas. Uptime Kuma comprueba la disponibilidad del servicio y Netshoot permite realizar pruebas de conectividad.

## Arquitectura

```mermaid
flowchart TD
    U[Usuario] -->|8010| P
    U -->|3011| M
    subgraph DMZ[Red DMZ - bridge]
        C[Cliente Netshoot]
        M[Uptime Kuma :3001]
    end
    P[Nginx :80 - conectado a ambas redes]
    C -->|HTTP| P
    M -->|HTTP /health| P
    subgraph INT[Red interna - internal: true]
        A1[API 1 :5000]
        A2[API 2 :5000]
        A3[API 3 :5000]
        R[Redis :6379]
        A1 --> R
        A2 --> R
        A3 --> R
    end
    P --> A1
    P --> A2
    P --> A3
```

| Servicio | Red | Puerto publicado | Función |
|---|---|---|---|
| proxy | dmz e interna | 8010:80 | Balanceo de carga |
| api | interna | Ninguno | API Flask con tres réplicas |
| redis | interna | Ninguno | Contador compartido y autenticación |
| monitor | dmz | 3011:3001 | Monitoreo HTTP |
| cliente | dmz | Ninguno | Pruebas de conectividad |

Cada réplica de la API tiene un límite de 0.5 CPU y 256 MiB de RAM. La API se ejecuta con un usuario sin privilegios y dispone de una ruta `/health` para comprobar su estado.

## Instalación y ejecución

Requisitos:

- Docker Desktop.
- Docker Compose.
- Git.

Clonar este repositorio y abrir una terminal PowerShell en la carpeta raíz del proyecto.

```powershell
Copy-Item .env.example .env
notepad .env
```

Sustituir el valor de ejemplo de REDIS_PASSWORD por una contraseña propia y guardar el archivo. No publicar el archivo .env.

Ejecutar:

```powershell
docker compose up -d --build --scale api=3
docker compose ps
curl.exe -i http://localhost:8010/
```

Direcciones de acceso:

- API: http://localhost:8010/
- Monitoreo: http://localhost:3011/

En Uptime Kuma, crear una cuenta local si se solicita y agregar un monitor HTTP(s) con la URL http://proxy/health, intervalo de 20 segundos y método GET.

Para detener el proyecto:

```powershell
docker compose down
```

## Evidencias de las pruebas

### 1. Servicios en ejecución

El comando docker compose ps muestra las tres réplicas de la API en estado healthy. Solo Nginx y Uptime Kuma tienen puertos publicados en el host.

![Servicios](evidencias/01-servicios.png)

### 2. Balanceo de carga

Se realizaron seis peticiones HTTP al proxy. Todas devolvieron 200 OK, alternando entre tres hostnames distintos. El contador aumentó de 2 a 7, demostrando que Redis comparte el estado entre las réplicas.

Esto aplica escalamiento horizontal y distribución de trabajo.

![Balanceo](evidencias/02-balanceo.png)

### 3. Alta disponibilidad

Se detuvo una réplica y se realizaron seis peticiones adicionales. Las otras dos réplicas continuaron respondiendo con HTTP 200.

Esto demuestra tolerancia a la caída de una instancia de la API, aunque no elimina otros puntos únicos de fallo.

![Alta disponibilidad](evidencias/03-alta-disponibilidad.png)

### 4. Caída total y recuperación

Al detener todas las réplicas mediante docker compose stop api, Nginx devolvió HTTP 502 Bad Gateway porque no tenía servidores de aplicación disponibles para atender la solicitud.

![Caída total](evidencias/04-caida-total.png)

Después se ejecutó docker compose start api. Las tres réplicas volvieron al estado healthy y el proxy respondió nuevamente con HTTP 200.

![Recuperación](evidencias/04b-recuperacion-servicio.png)

### 5. Aislamiento de red

Desde el cliente Netshoot, el intento de resolver y hacer ping a Redis falló, mientras que la petición HTTP al proxy devolvió 200 OK.

El cliente está en la DMZ y Redis en la red interna. Nginx conecta ambas redes para prestar el servicio sin exponer directamente la base de datos.

![Aislamiento](evidencias/05-aislamiento-red.png)

### 6. Usuario sin privilegios

El comando docker compose exec api id mostró uid=10001(appuser) y gid=10001(appgroup).

La API no se ejecuta como root, aplicando el principio de mínimo privilegio.

![Usuario](evidencias/06-usuario-sin-privilegios.png)

### 7. Límites de recursos y monitoreo

Se generaron solicitudes concurrentes desde el cliente y se observó el consumo mediante docker stats.

Las tres réplicas mostraron actividad de CPU y un límite de memoria de 256 MiB por contenedor.

![Consumo](evidencias/07a-limites-recursos.png)

Mediante docker inspect se confirmó que cada réplica tiene 500000000 NanoCPUs (0.5 CPU) y 268435456 bytes de memoria (256 MiB).

![Límites configurados](evidencias/07c-limites-configurados.png)

Uptime Kuma mostró el proxy en estado funcional con respuesta HTTP 200, permitiendo observar su disponibilidad y tiempo de respuesta.

![Monitoreo](evidencias/07b-monitoreo.png)

### 8. Protección de secretos

Se utilizó docker compose config --no-interpolate para comprobar las referencias a REDIS_PASSWORD sin revelar su valor real.

La contraseña se configura en el archivo .env, que está incluido en .gitignore. El archivo .env.example contiene únicamente un valor de ejemplo.

![Secretos](evidencias/08-secretos.png)

## Modelo de servicio en la nube

Si este proyecto se desplegara en una máquina virtual alquilada en la nube, correspondería a IaaS (Infraestructura como Servicio).

El proveedor administraría la infraestructura física y la virtualización, mientras que el usuario administraría el sistema operativo, Docker, las redes y la aplicación.

No sería PaaS porque el proveedor no estaría administrando la plataforma de ejecución, ni SaaS porque no se estaría contratando una aplicación terminada como servicio.

## Conclusión

Mediante este proyecto se aplicaron los conceptos de escalamiento horizontal, balanceo de carga, arquitectura cliente-servidor, segmentación de redes, seguridad, paralelismo y monitoreo de servicios utilizando Docker Compose.

Las pruebas realizadas permitieron comprobar el funcionamiento de la aplicación, su capacidad para continuar respondiendo ante la caída de una réplica y la correcta configuración de los límites de recursos.

## Video de demostración

En el siguiente video se demuestra el funcionamiento de la aplicación, el balanceo de carga, la alta disponibilidad, el aislamiento de redes, la seguridad y el monitoreo de los contenedores.

[Ver video de demostración en YouTube](https://youtu.be/HBU9W4tMzjs)

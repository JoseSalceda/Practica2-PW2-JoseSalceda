# Uso de IA en el desarrollo

Este documento resume como se uso la IA durante la practica 2. Los prompts no se plantearon como "hazme el codigo", sino como una forma de analizar el proyecto anterior, decidir que conservar, migrar el backend por partes y revisar errores antes de entregar.

La practica 1 ya tenia frontend Svelte, login, JWT, productos, usuarios, roles, uploads y una API Node/Express. En la practica 2 el trabajo principal fue sustituir ese backend por uno en Python, manteniendo el contrato con el frontend y anadiendo los requisitos avanzados pedidos.

## Registro de prompts e iteraciones

### 1. Analizar que habia que conservar de la practica 1

**Prompt inicial**

> Tengo una practica 1 con frontend Svelte y backend Node/Express. Para la practica 2 tengo que hacer el backend en Python. Ayudame a separar que cosas ya existen y debo conservar, y que cosas tengo que rehacer o mejorar.

**Respuesta obtenida**

La IA ayudo a separar el proyecto en dos partes:

- Lo que ya venia de la practica 1: pantallas Svelte, llamadas a `/api`, login, productos, usuarios, roles y formato de respuestas.
- Lo que habia que rehacer para la practica 2: backend Python, estructura por capas, persistencia SQLite, validaciones estrictas y errores globales.

**Refinamiento**

> No quiero cambiar el frontend si no es necesario. Quiero que el nuevo backend imite el contrato que ya consume Svelte.

**Resultado**

Se decidio mantener rutas y formatos existentes:

- `/api/login`
- `/api/register`
- `/api/productos`
- `/api/users`
- productos y usuarios con `_id`
- token JWT con `id`, `username` y `role`

Esto evito convertir la practica 2 en una reimplementacion completa de toda la app.

### 2. Disenar una base que no fuera temporal

**Prompt inicial**

> Proponme una estructura de backend FastAPI para migrar el backend de Node a Python cumpliendo primero lo minimo.

**Primera respuesta**

La primera idea era mas sencilla y rapida: concentrar bastante logica en rutas y hacer una version minima que funcionase cuanto antes.

**Refinamiento**

> Esa estructura me parece demasiado temporal. Prefiero tardar un poco mas pero dejar una base estable. Quiero que despues pueda anadir validaciones, excepciones globales y base de datos sin reorganizarlo todo.

**Resultado**

Se eligio una estructura por capas:

```text
router -> service -> repository -> model -> SQLite
```

Tambien se decidio usar SQLite desde el principio, aunque fuera parte avanzada, para no hacer una version en memoria que luego hubiera que sustituir.

### 3. Migrar autenticacion y usuarios por bloques

**Prompt inicial**

> Empecemos migrando autenticacion. Necesito que el login del backend Python sea compatible con el frontend actual y que respete los roles admin/user.

**Resultado**

Se implemento login con JWT, hash de contrasenas, usuarios iniciales y dependencias para usuario autenticado y admin.

**Refinamiento**

> Comprueba el token desde el punto de vista del frontend. No basta con que Swagger diga que funciona; tiene que incluir los campos que Svelte ya espera.

**Ajuste aplicado**

El token se dejo con `id`, `username`, `role` y expiracion. Despues se migraron las rutas de usuarios manteniendo permisos parecidos a la practica 1, pero con reglas mas claras:

- solo admin lista, crea y borra usuarios;
- el usuario puede editar su propio perfil;
- un usuario normal no puede cambiar su rol;
- no se devuelve el hash de contrasena.

### 4. Migrar productos manteniendo el contrato

**Prompt inicial**

> Ahora migra productos. El frontend ya espera nombre, precio, imagen, activo y `_id`. La API nueva debe comportarse igual para que no haya que tocar las pantallas.

**Resultado**

Se implementaron listado publico, busqueda por nombre y CRUD de productos para admin. Tambien se mantuvo la subida y servido de imagenes desde `/uploads`.

**Refinamiento**

> Revisa si el backend devuelve `id` o `_id`. El frontend de la practica 1 ya trabaja con `_id`, asi que la serializacion debe respetarlo.

**Ajuste aplicado**

Se anadio serializacion especifica para productos y usuarios, de forma que el backend Python mantuviera el formato que ya usaba Svelte.

### 5. Anadir requisitos avanzados

**Prompt inicial**

> Con lo minimo migrado, vamos a por los requisitos avanzados: validacion estricta, manejo global de excepciones y repositorios.

**Primera respuesta**

La IA propuso validaciones Pydantic y errores HTTP directos desde algunas partes de la logica.

**Refinamiento**

> Quiero que los servicios no dependan de FastAPI. Si hay errores de negocio, prefiero excepciones propias y que la capa HTTP las traduzca.

**Resultado**

Se anadieron:

- schemas Pydantic para productos, usuarios y registro;
- validaciones de username, password, precio, roles y campos obligatorios;
- excepciones de dominio como `NotFoundError`, `ConflictError` y `ForbiddenError`;
- handlers globales para devolver errores uniformes;
- repositorios para aislar SQLAlchemy de routers y servicios.

### 6. Revisar seguridad y casos limite

**Prompt inicial**

> Revisa el backend como si intentaras encontrar fallos antes de entregarlo: permisos, registro, validaciones y casos borde.

**Problemas detectados**

La revision encontro varios puntos a corregir:

- el registro publico no debia poder aceptar `role`;
- algunos errores de negocio debian ser 404, 409 o 403, no 500;
- las imagenes no debian validarse solo por extension;
- los updates no debian aceptar `null` y acabar en error de base de datos.

**Refinamiento**

> Corrige cada caso con la solucion mas simple que mantenga la arquitectura limpia y anade tests donde tenga sentido.

**Resultado**

Se creo un schema `RegisterRequest` separado para registro publico, se forzo `role="user"`, se endurecio la validacion de imagenes y se ampliaron los tests de API.

### 7. Preparar la entrega y comprobarla

**Prompt inicial**

> Quiero comprobar la practica como la comprobaria el profesor: Docker, tests, frontend y API desplegada.

**Problema detectado**

La configuracion inicial de Docker se parecia mas a desarrollo que a entrega, porque dependia demasiado del estado local.

**Refinamiento**

> Cambia Docker a modo entrega: imagenes construidas, sin recarga en caliente y con volumenes solo para datos persistentes.

**Resultado**

Docker Compose quedo preparado para levantar:

- backend FastAPI en `3000`;
- frontend Nginx en `8080`;
- volumen SQLite;
- volumen de uploads.

Tambien se creo un smoke test HTTP para comprobar login, productos, permisos, registro y usuarios contra la API desplegada.

## Analisis critico

### 1. Registro publico y rol admin

**Error**

En una version intermedia, el registro publico podia reutilizar un schema pensado para crear usuarios desde admin. Eso abria la posibilidad de aceptar un campo `role`.

**Por que era incorrecto**

Registro publico y creacion de usuarios por admin son contratos distintos. Un usuario anonimo nunca deberia poder elegir su rol.

**Correccion**

Se creo `RegisterRequest`, se prohibieron campos extra y el servicio fuerza siempre `role="user"`. Tambien se anadio un test especifico.

### 2. Servicios lanzando errores HTTP

**Error**

Una solucion rapida era lanzar `HTTPException` desde servicios.

**Por que era suboptimo**

Funcionaba, pero mezclaba logica de negocio con detalles del framework. Eso empeora la separacion por capas.

**Correccion**

Se cambiaron por excepciones propias de dominio y handlers globales en FastAPI.

### 3. Riesgo de migrar demasiadas cosas de la practica 1

**Error posible**

El backend anterior tenia mas piezas que las necesarias para la practica 2, como Redis, carrito o GraphQL.

**Por que era suboptimo**

Migrarlo todo habria aumentado complejidad sin aportar a los requisitos pedidos.

**Correccion**

Se mantuvo el contrato necesario para el frontend y se centro el backend Python en productos, usuarios, JWT, SQLite, validaciones y errores globales.

### 4. Docker orientado a desarrollo

**Error**

La primera configuracion era comoda para programar, pero menos estable para entregar.

**Por que era suboptimo**

Los bind mounts y la recarga automatica pueden depender del estado local del ordenador y generar fallos ajenos a la practica.

**Correccion**

Se dejo Docker como despliegue de entrega: imagenes construidas, sin `--reload` y con volumenes solo para datos.

## Conclusión

La conclusion fue que la IA fue mas util como apoyo para revisar decisiones y detectar fallos que como generador directo de codigo. Las partes importantes fueron los refinamientos: pedir compatibilidad con la practica 1, rechazar una estructura temporal, separar errores de dominio y comprobar seguridad antes de entregar.

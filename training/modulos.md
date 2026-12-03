# Módulos de capacitación

Cada módulo puede trabajarse en una microlección de 20 minutos: revisen el
ejemplo, identifiquen el riesgo y acuerden una prueba o acción para el PR.
Los identificadores entre paréntesis coinciden con `mapping.yml`.

## Consultas SQL parametrizadas (`sql`)

Una consulta que interpola datos puede cambiar su significado. Pasen los datos
como parámetros a `execute` y no construyan condiciones con texto del usuario.
Resuelvan la [kata SQL](katas/sql/README.md) y prueben una búsqueda normal y
una entrada de inyección.

## Salida HTML y prevención de XSS (`xss`)

Traten nombres y búsquedas como datos no confiables. Usen plantillas con
autoescape y eviten marcar como seguro el HTML recibido. Completen la
[kata XSS](katas/xss/README.md) y verifiquen que el texto no cree etiquetas.

## Almacenamiento seguro de contraseñas (`passwords`)

Usen una función específica para contraseñas, con sal y costo adecuado, como
scrypt o Argon2; nunca guarden texto plano ni sustituyan esa función por MD5 o
SHA-256 simple. Completen la [kata de contraseñas](katas/passwords/README.md) y
comprueben claves correctas e incorrectas.

## Autorización por objeto (`acceso`)

Autenticarse no autoriza acceder a todas las citas. En el servidor verifiquen el
rol y la relación del usuario con cada objeto. Diseñen pruebas para una cita
propia, una ajena y usuarios de otros roles.

## Gestión de secretos (`secretos`)

Mantengan credenciales fuera del código y de los commits. Utilicen variables de
entorno o un gestor apropiado y limiten sus permisos. Ante una exposición,
revoquen o roten el secreto y sigan el proceso del equipo.

## Datos sensibles en registros (`logs`)

No registren contraseñas, tokens ni detalles clínicos innecesarios. Revisen
mensajes y argumentos de logs, incluidas excepciones; registren el evento sin
reproducir su contenido sensible y comprueben el resultado con una prueba.

## Prevención de SSRF (`ssrf`)

Una URL controlada por el usuario puede dirigir una solicitud a servicios
internos. Eviten aceptar destinos arbitrarios; cuando exista una necesidad real,
definan destinos permitidos, validen esquema y resolución, y controlen
redirecciones. Prueben direcciones internas y redirecciones inesperadas.

## Validación de rutas (`rutas`)

No permitan que un nombre proporcionado por el usuario salga del directorio
previsto. Resuelvan y comprueben la ruta final, incluidos enlaces simbólicos;
prueben rutas normales y entradas como `../`.

## Ejecución segura de comandos (`comandos`)

Prefieran APIs del lenguaje a invocar una shell. Si hace falta ejecutar un
programa, usen argumentos separados, sin `shell=True`, y validen los valores
aceptados. Comprueben entradas que incluyan separadores de comandos.

## Criptografía segura (`criptografia`)

Usen primitivas y bibliotecas mantenidas, apropiadas para cada propósito. No
empleen algoritmos obsoletos para proteger datos; para contraseñas apliquen el
módulo `passwords`. Revisen el algoritmo, su uso y la gestión de claves.

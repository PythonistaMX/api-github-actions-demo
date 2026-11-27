"""Configuración común de pytest.

Se ejecuta antes de importar los módulos de prueba, así que las variables
quedan listas cuando ``apiflaskdemo.settings`` las lee.

Si el entorno no trae ``APP_SECRET_KEY`` ni ``APP_SECURITY_PASSWORD_SALT``
(por ejemplo, en CI sin secretos o en local), se genera un valor aleatorio
por ejecución. Así no hay credenciales escritas en el código.
"""

import os
import secrets

for _variable in ("APP_SECRET_KEY", "APP_SECURITY_PASSWORD_SALT"):
    if not os.environ.get(_variable):
        os.environ[_variable] = secrets.token_hex(32)

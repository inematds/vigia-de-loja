# Vigia de Loja

[![Vigia de Loja: si alguien toma un producto, lo esconde y sale sin pagar, recibes un aviso. Versión 1: tienda simulada](guia/assets/banner-es.jpg)](https://inematds.github.io/vigia-de-loja/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Mientras atiendes, alguien puede tomar un producto, esconderlo y salir sin pagar. Vigia de Loja es un kit gratis para quienes
tienen una tienda pequeña. Sigue los gestos, los relaciona entre sí (mano en el estante, mano junto al cuerpo, salida sin pasar
por la caja) y genera un aviso para que una persona lo revise. **Esta versión funciona en una tienda simulada con muñecos.**
La conexión con la cámara ya está implementada, pero aún no se ha probado con imágenes reales. Para usar la simulación solo
necesitas Python 3.10 o una versión posterior.

## 📖 Guía de uso

Guía completa, sin tecnicismos: **https://inematds.github.io/vigia-de-loja/guia/es/**

Para construir el kit desde cero: [PLAYBOOK.md](PLAYBOOK.md) (en portugués)

## Para empezar sin programar

Necesitas una computadora con [Claude Code](https://code.claude.com/docs/en/setup) o
[Codex](https://developers.openai.com/codex/cli). Ambos pueden requerir una suscripción de pago. Abre uno de los dos en
una carpeta tuya y pega este texto:

```text
Lee el repositorio https://github.com/inematds/vigia-de-loja (empieza por el README). Explícame con palabras sencillas qué hace hoy Vigia de Loja, qué sigue siendo una simulación y en qué se equivoca. No instales ni cambies nada hasta que te dé el sí. Cuando te dé el sí, descarga el kit en una carpeta mía, ejecuta las pruebas, muéstrame que pasaron y abre el panel de la tienda simulada en mi navegador. Ejecuta conmigo las 8 escenas y explícame por qué cada una dio Normal o Alerta. No descargues modelos de IA, no actives ninguna cámara ni uses servicios de pago sin que te lo pida. Recuerda siempre que una alerta es una solicitud de revisión, no una acusación.
```

## Uso responsable y privacidad

- **Una alerta no es una acusación.** Indica que ocurrieron tres gestos en secuencia. Una persona revisa la grabación antes
  de acercarse a alguien. El programa nunca debe bloquear, denunciar ni exponer a nadie por su cuenta.
- **Sin reconocimiento facial.** Cada persona recibe un número de seguimiento, sin vínculo con visitas anteriores.
- **Sin perfiles basados en la apariencia.** La ropa, el color de piel, la edad y el género quedan fuera de todas las reglas.
  El sistema identifica al personal por la zona que pisa, no por el uniforme.
- **Sin almacenar imágenes.** El registro guarda en texto la hora, los gestos, el puntaje y la respuesta de quien hizo la
  revisión. El panel muestra muñecos.
- **Plazo de conservación.** Cada aviso se borra después de `guardar_dias` (7 en el kit). La limpieza se ejecuta al abrir
  el panel, cada hora y con cada aviso nuevo. Si el programa está cerrado, se ejecuta la próxima vez que se abra el panel
  o cuando uses el comando `limpar`.
- **Aviso de cámara.** Pon un letrero visible en la entrada e indica para qué se usa la cámara.
- **LGPD.** La imagen y los movimientos de las personas son datos personales. Antes de usar una cámara, consulta con quien
  se encarga de los asuntos legales de la tienda para confirmar la finalidad, el plazo, quién tiene acceso y cómo atender
  las solicitudes de información.
  [Texto de la ley](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## En qué se equivoca

- **Alerta falsa.** La persona toca el estante, deja el producto y se guarda su propio celular. Los gestos son iguales. El
  caso está en la simulación (`celular_no_bolso`) y la prueba garantiza que siga documentado.
- También generan alertas falsas acciones como sostener el producto contra el pecho o cruzar los brazos justo después de
  tocar el estante.
- **Casos que no detecta.** Una mano oculta detrás de alguien, un producto que alguien mete en una bolsa o un carrito, una
  persona que sale del encuadre y vuelve con otro número, alguien que se detiene en la caja y paga solo una parte, o un
  cliente que entra en la zona del personal.
- **Señal antigua.** El puntaje se reduce a la mitad cada 5 minutos. Si alguien esconde un producto y tarda más de unos
  cuatro minutos y medio en salir, no se genera una alerta. El ajuste es `meia_vida`.
- **Cámara real.** Aún no se ha probado. No hay una tasa de aciertos con imágenes reales. Los resultados de abajo solo
  miden el funcionamiento de las reglas con muñecos.

| Lectura de los puntos del cuerpo (simulación) | Resultado esperado |
|---|---|
| buena (temblor de 1 px, falta el 3 % de los puntos) | 1600 de 1600 |
| media (temblor de 2 px, falta el 5 %) | 1584 de 1600 |
| mala (temblor de 3 px, falta el 10 %) | 1456 de 1600 |

Medición del 16/12/2026 con `python3 -m vigia medir`, con 8 casos repetidos 200 veces cada uno. El resultado esperado
incluye la alerta falsa conocida.

## Cuánto cuesta

La guía y el kit son gratuitos, y la tienda simulada se ejecuta en tu computadora sin cobro por uso. Para que la IA lo instale por ti, necesitas Claude Code o Codex, que pueden requerir una suscripción de pago: consulta el precio en el sitio oficial. Quien usa la terminal solo necesita Python.

- **🧠 IA:** Claude Code o Codex lee el kit, lo instala con tu permiso y explica las escenas. Esto consume el límite de tu plan.
- **⚙️ Programa, sin IA:** La tienda simulada, las reglas, el panel, los avisos y las pruebas se ejecutan en tu computadora, solo con Python. No consumen IA.

## Qué incluye el kit

Este kit te ayuda a ver, en una tienda simulada, cómo un programa relaciona los gestos de tomar, esconder y salir sin pasar por caja y llama a una persona para que revise. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Reglas de los gestos](vigia/regras.py)**: relacionan la mano en el estante, la mano junto al cuerpo y la salida sin pasar por caja; los tres, con un puntaje alto, abren la alerta.
- **[Panel de la tienda](vigia/painel.html)**: muestra en el navegador el plano, los muñecos, la secuencia de gestos, el puntaje de atención y la cola de casos pendientes de revisar.
- **[Tienda simulada con 8 escenas](vigia/simulacao.py)**: muestra muñecos que pagan, devuelven o esconden, e incluye una falsa alerta ya conocida.
- **[Registro de los avisos](vigia/registro.py)**: guarda la hora, los gestos, el puntaje y tu respuesta, sin imagen ni nombre, y borra cada aviso cuando vence el plazo.
- **[Archivo de la tienda](loja.json)**: define las zonas del plano (estantes, caja, salida y personal), los ajustes de las reglas y los días que se guardan los registros.

**Qué más incluye**

- **[Playbook con pedidos listos (en portugués)](PLAYBOOK.md)**: enseña a armar el proyecto desde cero, en 7 pasos, con textos para pegar en la IA y una verificación en cada paso.
- **[Medidor de las reglas](vigia/__main__.py)**: empeora a propósito la lectura de los muñecos y cuenta cuántas escenas siguen dando el resultado esperado.
- **[31 pruebas automáticas](tests/test_vigia.py)**: verifican las 8 escenas, el puntaje, el plazo de los registros, el registro sin imagen y el panel cerrado a otros sitios.
- **[Conexión con la cámara (sin probar)](vigia/detector.py)**: trae el código que leería una cámara o un video; falta probarlo con imágenes reales y requiere programas aparte.

---

## Instalación técnica

### Requisitos previos

- Python 3.10 o una versión posterior. No necesitas instalar bibliotecas.
- Probado en Linux con Python 3.12 el 16/12/2026.

### Descargar, probar y abrir

```bash
git clone https://github.com/inematds/vigia-de-loja.git
cd vigia-de-loja
python3 -m unittest            # Ran 31 tests ... OK
python3 -m vigia simular       # 8 de 8 casos com o resultado esperado
python3 -m vigia painel        # abra http://127.0.0.1:8765
```

### Comandos

| Comando | Qué hace |
|---|---|
| `python3 -m vigia simular [caso]` | ejecuta los casos en la terminal, gesto por gesto |
| `python3 -m vigia medir` | degrada la lectura a propósito y cuenta los aciertos de las reglas |
| `python3 -m vigia painel [--porta N]` | abre el panel local con la simulación |
| `python3 -m vigia limpar` | borra de inmediato los registros cuyo plazo venció |
| `python3 -m vigia camera --fonte X --modelo Y` | usa una cámara o un video. **Sin pruebas con imágenes reales** |

La simulación solo funciona con el plano de ejemplo porque los muñecos siguen recorridos fijos. Si usas otras zonas, los
comandos se detienen y explican el motivo. Puedes cambiar libremente los ajustes de `regras`. Las opciones `--loja arquivo.json`
y `--dados arquivo.jsonl` van antes del subcomando, como en `python3 -m vigia --loja ajustes.json painel`.

### Cómo funciona por dentro

```text
detector (simulación o cámara) -> Quadro(t, personas: id, recuadro, puntos del cuerpo)
   -> reglas (zonas + gestos + puntaje) -> eventos -> registro (texto, con plazo de conservación) -> panel (una persona revisa)
```

| Archivo | Para qué sirve |
|---|---|
| `loja.json` | tamaño de la pantalla, zonas, ajustes de las reglas y plazo de conservación |
| `vigia/tipos.py` | el contrato entre el detector y las reglas |
| `vigia/loja.py` | lee `loja.json`, explica los errores y enumera todos los ajustes |
| `vigia/regras.py` | procesa la secuencia de gestos, la reducción del puntaje y los niveles, sin usar archivos, red ni reloj |
| `vigia/simulacao.py` | contiene la tienda dibujada y los 8 casos. Solo entrega los datos que entregaría una cámara |
| `vigia/detector.py` | adaptador de Ultralytics (pose + ByteTrack) con importación diferida |
| `vigia/registro.py` | avisos en texto con borrado automático |
| `vigia/painel.py`, `painel.html` | servidor local y pantalla del panel |
| `tests/test_vigia.py` | las pruebas |

Acercarse al estante lleva el puntaje a 20, llevar la mano junto al cuerpo lo lleva a 65 y salir sin pasar por la caja suma
35 puntos. A partir de 50, la secuencia se clasifica como `SUSPEITO`. Para generar un `ALERTA`, deben ocurrir los tres
gestos y el puntaje debe llegar a 70 o más. Pasar 3 segundos en la caja o devolver el producto reinicia el puntaje a cero.

### Cámara (próxima etapa)

El adaptador requiere la biblioteca `ultralytics` y un archivo de modelo de estimación de pose. **El kit no instala ni
descarga ninguno de los dos.** Si falta el archivo del modelo, el programa se detiene y explica el motivo. Antes de usar
la cámara, lee la licencia de Ultralytics (AGPL-3.0 o comercial), vuelve a dibujar las zonas en `loja.json` sobre la imagen
de tu cámara, conserva en `tela` la misma relación de aspecto del video y asegúrate de tener al menos 4 fotogramas por
segundo. Puedes usar otro detector si tiene `.simulacao` y `.quadros()`.

### Pruebas

Las 31 pruebas cubren los 8 casos con 50 variaciones de temblor cada uno, el caso del personal sin su zona asignada
(que debe generar una alerta), la caída del puntaje con el tiempo, la cámara congelada, el plazo de conservación, el
registro sin imágenes, el rechazo de solicitudes de otros sitios por parte del panel y la comprobación de que no se
carga ningún modelo.

## El proceso, de principio a fin

1. 🧠 **Zonas en `loja.json`.** El plano de ejemplo ya viene listo. Las zonas de tu tienda solo se usan en el modo cámara.
2. ⚙️ **Probar las reglas.** Ejecuta `python3 -m unittest` y `python3 -m vigia simular`.
3. ⚙️ **Abrir el panel.** Ejecuta `python3 -m vigia painel`. El detector entrega los puntos, las reglas calculan el puntaje y la alerta entra en la cola.
4. 🧠 **Revisar.** Mira la grabación de la hora indicada y marca "Nada de errado" o "Merece atenção".
5. ⚙️ **Borrar al vencer el plazo.** El borrado es automático con el panel abierto. Si el panel permanece cerrado, programa la ejecución de `python3 -m vigia limpar`.
6. 🧠 **Guía.** El texto se actualiza en portugués, pasa por el traductor y se guarda en `guia/`, `guia/en/` y `guia/es/` en el mismo commit.
7. 🧠 **Próxima etapa.** Aprueba el modelo de estimación de pose, haz pruebas con una grabación autorizada y solo entonces considera usar una cámara real.
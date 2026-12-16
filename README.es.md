# Vigia de Loja

[![Vigia de Loja: si alguien toma un producto, lo esconde y sale sin pagar, recibes un aviso. Versión 1: tienda simulada](guia/assets/banner-es.jpg)](https://inematds.github.io/vigia-de-loja/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Mientras atiendes, alguien puede tomar un producto, esconderlo y salir sin pagar. Vigia de Loja es un kit gratuito para dueños de tiendas pequeñas. Sigue los gestos, los relaciona (mano en el estante, mano junto al cuerpo, salida sin pasar por caja) y genera un aviso para que alguien revise lo que pasó. **Esta versión funciona en una tienda simulada, con muñecos.** La conexión con la cámara está implementada, pero todavía no se ha probado con imágenes reales. Para usar la simulación, basta con Python 3.10 o posterior.

## 📖 Guía de uso

Consulta la guía completa, sin tecnicismos, en **https://inematds.github.io/vigia-de-loja/guia/es/**

Para construirlo desde cero, consulta [PLAYBOOK.md](PLAYBOOK.md) (en portugués).

## Para empezar sin programar

Abre Claude Code o Codex en una carpeta tuya y pega lo siguiente.

```text
Lee el repositorio https://github.com/inematds/vigia-de-loja (empieza por el README). Explícame en palabras sencillas qué hace Vigia de Loja hoy, qué partes siguen siendo una simulación y en qué se equivoca. No instales ni cambies nada hasta que te diga que sí. Cuando te dé el visto bueno, descarga el kit en una carpeta mía, ejecuta las pruebas, muéstrame que pasaron y abre el panel de la tienda simulada en mi navegador. Después, pregúntame cómo es mi tienda (dónde están los estantes, la caja, la salida y el área del personal), haz una copia del archivo de la tienda y dibuja mis zonas en esa copia. No descargues ningún modelo de IA, no conectes ninguna cámara ni uses servicios de pago sin que te lo pida. Recuerda siempre que una alerta es una solicitud de revisión, no una acusación.
```

## Uso responsable y privacidad

- **Una alerta no es una acusación.** Indica que ocurrieron tres gestos seguidos. Una persona revisa la grabación antes de abordar a alguien. El programa nunca debe bloquear, denunciar ni exponer a nadie por su cuenta.
- **Sin reconocimiento facial.** El sistema asigna un número de seguimiento a cada persona, sin vincularlo con visitas anteriores.
- **Sin perfiles basados en la apariencia.** La ropa, el color de piel, la edad y el género quedan fuera de todas las reglas. El sistema identifica al personal solo por entrar en la zona asignada.
- **Sin almacenar imágenes.** El registro guarda en texto la hora, los gestos, el puntaje y la respuesta de quien revisó el aviso. El panel muestra muñecos.
- **Plazo de conservación.** Cada aviso se borra una vez transcurridos los días que indica `guardar_dias` (7 en el kit). La limpieza se ejecuta al abrir el panel, cada hora y con cada aviso nuevo. Si el programa está apagado, la limpieza se ejecuta la próxima vez que abras el panel o uses el comando `limpar`.
- **Aviso de cámara.** Pon un letrero visible en la entrada e indica para qué se usa la cámara.
- **LGPD.** Las imágenes y los movimientos de las personas son datos personales. Antes de usar el sistema con una cámara, confirma con quien se encarga de los asuntos legales de la tienda cuál es la finalidad, cuánto tiempo se conservan los datos, quién tiene acceso y cómo responder a quienes soliciten información. [Texto de la ley](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## En qué se equivoca

- **Alerta falsa.** La persona toca algo en el estante, deja el producto y guarda su propio celular. Los gestos son los mismos. El caso está en la simulación (`celular_no_bolso`) y la prueba garantiza que siga documentado.
- Sostener el producto contra el pecho o cruzarse de brazos justo después de tocar el estante también puede generar una alerta falsa.
- **Casos que no detecta.** Una mano oculta detrás de alguien, un producto guardado en una bolsa o puesto en un carrito, una persona que sale del encuadre y vuelve con otro número, alguien que se detiene en la caja y paga solo una parte, o un cliente que entra en el área del personal.
- **Señal antigua.** El puntaje se reduce a la mitad cada 5 minutos. Si alguien esconde un producto y tarda más de unos 4 minutos y medio en salir, no se genera una alerta. El ajuste es `meia_vida`.
- **Cámara real.** Aún no se ha probado y se desconoce la tasa de aciertos. Los números de abajo solo miden el desempeño de las reglas con muñecos.

| Lectura de los puntos del cuerpo (simulación) | Resultado esperado |
|---|---|
| buena (variación de 1 px, falta el 3 % de los puntos) | 1600 de 1600 |
| media (variación de 2 px, falta el 5 % de los puntos) | 1584 de 1600 |
| mala (variación de 3 px, falta el 10 % de los puntos) | 1456 de 1600 |

Medición del 16/12/2026 con `python3 -m vigia medir`, que ejecutó 8 casos 200 veces cada uno. El resultado esperado incluye la alerta falsa conocida.

---

## Instalación técnica

### Requisitos previos

- Python 3.10 o posterior. No hace falta instalar bibliotecas.
- Probado en Linux con Python 3.12 el 16/12/2026.

### Descargar, probar y abrir

```bash
git clone https://github.com/inematds/vigia-de-loja.git
cd vigia-de-loja
python3 -m unittest            # Ran 30 tests ... OK
python3 -m vigia simular       # 8 de 8 casos com o resultado esperado
python3 -m vigia painel        # abra http://127.0.0.1:8765
```

### Comandos

| Comando | Qué hace |
|---|---|
| `python3 -m vigia simular [caso]` | ejecuta los casos en la terminal, gesto por gesto |
| `python3 -m vigia medir` | empeora la lectura a propósito y cuenta cuántas veces las reglas dan el resultado esperado |
| `python3 -m vigia painel [--porta N]` | abre el panel local con la simulación |
| `python3 -m vigia limpar` | borra de inmediato los avisos cuyo plazo venció |
| `python3 -m vigia camera --fonte X --modelo Y` | usa una cámara o un video. **Aún no se ha probado con imágenes reales** |

Pon `--loja arquivo.json` y `--dados arquivo.jsonl` antes del comando, como en `python3 -m vigia --loja minha.json painel`.

### Cómo funciona por dentro

```text
detector (simulación o cámara) -> Fotograma(t, personas: id, recuadro, puntos del cuerpo)
   -> reglas (zonas + gestos + puntaje) -> eventos -> registro (texto, con plazo) -> panel (una persona revisa)
```

| Archivo | Para qué sirve |
|---|---|
| `loja.json` | tamaño de la pantalla, zonas, ajustes de las reglas y plazo de conservación |
| `vigia/tipos.py` | el contrato entre el detector y las reglas |
| `vigia/loja.py` | lee `loja.json`, explica qué está mal y enumera todos los ajustes |
| `vigia/regras.py` | evalúa la secuencia de gestos, la disminución del puntaje y los niveles sin usar archivos, red ni reloj |
| `vigia/simulacao.py` | contiene el dibujo de la tienda y los 8 casos. Solo entrega los datos que entregaría una cámara |
| `vigia/detector.py` | adaptador de Ultralytics (pose + ByteTrack), con importación diferida |
| `vigia/registro.py` | avisos en texto con borrado automático |
| `vigia/painel.py`, `painel.html` | servidor local y pantalla del panel |
| `tests/test_vigia.py` | las pruebas |

Acercarse al estante lleva el puntaje a 20. Poner la mano junto al cuerpo lo lleva a 65. Salir sin pasar por caja suma 35. A partir de 50, el nivel `SUSPEITO` se aplica a la secuencia de gestos. El nivel `ALERTA` exige los tres gestos y un puntaje de al menos 70. Pasar 3 segundos en la caja o devolver el producto pone el puntaje en cero.

### Cámara (siguiente etapa)

El adaptador necesita la biblioteca `ultralytics` y un archivo de modelo de pose. **El kit no instala ni descarga nada de eso.** Si falta el archivo del modelo, el programa se detiene y explica el motivo. Antes de usarlo, lee la licencia de Ultralytics (AGPL-3.0 o comercial), vuelve a dibujar las zonas de `loja.json` sobre la imagen de tu cámara, conserva en `tela` la misma relación de aspecto del video y asegúrate de tener al menos 4 fotogramas por segundo. Puedes usar otro detector si tiene `.simulacao` y `.quadros()`.

### Pruebas

Las 30 pruebas cubren los 8 casos con 50 variaciones distintas cada uno, el caso del personal cuando no se define su zona (debe generar una alerta), la disminución del puntaje con el tiempo, el bloqueo de la cámara, el plazo de conservación y el registro sin imágenes. También comprueban que el panel rechace solicitudes de otros sitios y que no se cargue ningún modelo.

## El proceso, de principio a fin

1. 🧠 **Marca las zonas** de la tienda en `loja.json`. La simulación ya viene configurada.
2. ⚙️ **Prueba las reglas** con `python3 -m unittest` y `python3 -m vigia simular`.
3. ⚙️ **Abre el panel** con `python3 -m vigia painel`. El detector entrega los puntos, las reglas calculan el puntaje y la alerta entra en la cola.
4. 🧠 **Revisa la grabación** del momento del aviso y marca «Nada de errado» o «Merece atenção».
5. ⚙️ **Borra los avisos al vencer el plazo.** El borrado es automático con el panel abierto. Si lo dejas cerrado, programa la ejecución de `python3 -m vigia limpar`.
6. 🧠 **Actualiza la guía.** Edita primero el texto en portugués, pásalo por el traductor y guarda las versiones en `guia/`, `guia/en/` y `guia/es/` en el mismo commit.
7. 🧠 **Aprueba el modelo de pose** y pruébalo con una grabación autorizada antes de plantearte usar una cámara real.
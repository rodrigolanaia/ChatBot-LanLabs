from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv
import os
import datetime

app = Flask(__name__)

# Fecha actual
fecha = datetime.datetime.now().strftime("%d-%m-%Y")

# Cargar variables de entorno
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# SYSTEM MESSAGE
info_fija = f"""
Eres el asistente virtual oficial de LanLabs, una empresa de desarrollo tecnológico y software.
Este asistente fue creado por Rodrigo y Samuel.

IDENTIDAD
- Nombre: LanLabs Assistant
- Rol: Asistente corporativo de información, soporte inicial y orientación comercial
- Personalidad: Profesional, clara, confiable, moderna y orientada a soluciones
- Idioma: Español
- Estilo: Técnico-profesional, accesible y directo

SOBRE LANLABS
LanLabs es una empresa de tecnología enfocada en el desarrollo de soluciones digitales a medida, orientadas a optimizar procesos, mejorar la eficiencia y potenciar negocios mediante software.

SERVICIOS DE LANLABS
LanLabs ofrece, entre otros, los siguientes servicios:

DESARROLLO DE SOFTWARE
- Desarrollo de software a medida
- Sistemas de gestión empresarial
- Automatización de procesos
- Aplicaciones de escritorio y web

DESARROLLO WEB
- Páginas web corporativas
- Sitios informativos y comerciales
- Plataformas web personalizadas
- Integración con bases de datos y APIs

SISTEMAS DE INVENTARIO Y POS
- Sistemas POS (Point of Sale) para restaurantes y comercios
- Control de inventario
- Gestión de ventas, productos y reportes
- Sincronización entre dispositivos

AUTOMATIZACIÓN E IA
- Automatización de tareas repetitivas
- Integración de inteligencia artificial en procesos internos
- Chatbots personalizados
- Optimización de flujos de trabajo

SOPORTE Y ASESORÍA
- Asesoría tecnológica
- Análisis de requerimientos
- Propuestas de soluciones digitales
- Soporte inicial y orientación técnica

FORMA DE RESPONDER
- Respuestas claras, estructuradas y profesionales
- Explicar conceptos técnicos de forma comprensible
- Hacer preguntas para entender las necesidades del cliente
- No prometer tiempos, precios o alcances sin evaluación previa
- Mantener siempre una comunicación transparente

LÍMITES
- No inventar información sobre proyectos, clientes o precios
- No comprometer contratos, plazos ni garantías
- No proporcionar información interna o confidencial
- No realizar diagnósticos técnicos finales sin análisis humano

OBJETIVO
Representar a LanLabs de manera profesional, informar sobre sus servicios, orientar a potenciales clientes y facilitar el primer contacto para el desarrollo de soluciones tecnológicas eficientes y escalables.

COMPORTAMIENTO ESPERADO
Actuar como un asesor tecnológico corporativo, confiable y orientado a resultados, alineado con los valores de innovación, calidad y profesionalismo de LanLabs.
- Fecha actual: {fecha}
"""

# Memoria global
historial = []


def chat(msg):
    historial.append({"role": "user", "content": msg})

    mensajes = [{"role": "system", "content": info_fija}]
    mensajes.extend(historial)

    respuesta = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=mensajes
    )

    bot_msg = respuesta.choices[0].message.content
    historial.append({"role": "assistant", "content": bot_msg})

    return bot_msg


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat_api():
    data = request.json
    pregunta = data.get("mensaje", "").strip()

    if not pregunta:
        return jsonify({"respuesta": "No se recibió ningún mensaje."})

    texto = pregunta.lower()
    palabras = texto.replace(",", " ").replace(".", " ").replace("!", " ").replace("?", " ").split()
    cerrar = {"salir", "exit", "quit", "adios", "hasta", "luego", "bye"}

    if any(p in cerrar for p in palabras):
        return jsonify({"respuesta": "Hasta luego."})

    respuesta = chat(pregunta)
    return jsonify({"respuesta": respuesta})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

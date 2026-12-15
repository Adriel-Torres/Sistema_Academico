import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Contadores y registro en memoria de estudiantes ingresados
total_estudiantes = 0
total_aprobados = 0
total_reprobados = 0
registros = []


def evaluar_estudiante(nombre_apellido, nota_medio_ciclo, nota_fin_ciclo, puntaje_asistencia, nota_recuperacion=None):
    global total_estudiantes, total_aprobados, total_reprobados

    # Paso 4: Incrementar total_estudiantes en 1
    total_estudiantes = total_estudiantes + 1

    # Paso 9: Evaluar asistencia (< 75 reprueba por faltas)
    if puntaje_asistencia < 75:
        # Paso 10 y 11
        estado = "El estudiante reprueba por faltas"
        total_reprobados = total_reprobados + 1
        promedio_ciclo_texto = "-"
        promedio_rec_texto = "-"
        nota_rec_texto = "-"
    else:
        # Paso 12: Calcular Promedio_ciclo = (medio + fin) / 2
        promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2
        promedio_ciclo_texto = f"{promedio_ciclo:.2f}"
        promedio_rec_texto = "-"
        nota_rec_texto = "-"

        # Paso 13: Evaluar si Promedio_ciclo < 4
        if promedio_ciclo < 4:
            # Paso 14 y 15
            estado = "El estudiante reprueba por notas"
            total_reprobados = total_reprobados + 1
        else:
            # Paso 16: Evaluar si Promedio_ciclo >= 7
            if promedio_ciclo >= 7:
                # Paso 17
                estado = "El estudiante aprueba con notas de medio ciclo y fin de ciclo"
                total_aprobados = total_aprobados + 1
            else:
                # Paso 18: Proceso de recuperación (promedio entre 4 y menor a 7)
                if nota_recuperacion is None:
                    # Revertir contador de este intento si aún falta ingresar nota de recuperación
                    total_estudiantes = total_estudiantes - 1
                    return None
                nota_rec_texto = f"{nota_recuperacion:.2f}"
                promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2
                promedio_rec_texto = f"{promedio_recuperacion:.2f}"

                if promedio_recuperacion >= 7:
                    estado = "El estudiante debe dar la prueba de recuperación — El estudiante aprueba con el examen de recuperación"
                    total_aprobados = total_aprobados + 1
                else:
                    estado = "El estudiante debe dar la prueba de recuperación — El estudiante reprueba por notas con el examen de recuperación"
                    total_reprobados = total_reprobados + 1

    fila = {
        "numero": total_estudiantes,
        "nombre_apellido": nombre_apellido,
        "nota_medio_ciclo": f"{nota_medio_ciclo:.2f}",
        "nota_fin_ciclo": f"{nota_fin_ciclo:.2f}",
        "puntaje_asistencia": f"{puntaje_asistencia:.2f}",
        "promedio_ciclo": promedio_ciclo_texto,
        "nota_recuperacion": nota_rec_texto,
        "promedio_recuperacion": promedio_rec_texto,
        "estado": estado,
    }
    registros.append(fila)
    return fila


@app.route("/", methods=["GET", "POST"])
def index():
    requiere_recuperacion = False
    borrador = {}
    error = None

    if request.method == "POST":
        accion = request.form.get("accion", "evaluar")

        if accion == "reiniciar":
            global total_estudiantes, total_aprobados, total_reprobados, registros
            total_estudiantes = 0
            total_aprobados = 0
            total_reprobados = 0
            registros = []
            return redirect(url_for("index"))

        try:
            nombre_apellido = request.form.get("nombre_apellido", "").strip()
            nota_medio_ciclo = float(request.form.get("nota_medio_ciclo", ""))
            nota_fin_ciclo = float(request.form.get("nota_fin_ciclo", ""))
            puntaje_asistencia = float(request.form.get("puntaje_asistencia", ""))
            nota_rec_raw = request.form.get("nota_recuperacion", "").strip()

            if not nombre_apellido:
                error = "Debe ingresar el nombre y apellido del estudiante."
            else:
                # Verificar si entra al paso 18 (asistencia >= 75 y 4 <= promedio_ciclo < 7)
                promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2
                entra_recuperacion = (puntaje_asistencia >= 75) and (4 <= promedio_ciclo < 7)

                if entra_recuperacion and nota_rec_raw == "":
                    requiere_recuperacion = True
                    borrador = {
                        "nombre_apellido": nombre_apellido,
                        "nota_medio_ciclo": nota_medio_ciclo,
                        "nota_fin_ciclo": nota_fin_ciclo,
                        "puntaje_asistencia": puntaje_asistencia,
                        "promedio_ciclo": f"{promedio_ciclo:.2f}",
                    }
                else:
                    nota_rec = float(nota_rec_raw) if nota_rec_raw != "" else None
                    evaluar_estudiante(
                        nombre_apellido=nombre_apellido,
                        nota_medio_ciclo=nota_medio_ciclo,
                        nota_fin_ciclo=nota_fin_ciclo,
                        puntaje_asistencia=puntaje_asistencia,
                        nota_recuperacion=nota_rec,
                    )
        except ValueError:
            error = "Ingrese valores numéricos válidos en las notas y asistencia."

    return render_template(
        "index.html",
        registros=registros,
        total_estudiantes=total_estudiantes,
        total_aprobados=total_aprobados,
        total_reprobados=total_reprobados,
        requiere_recuperacion=requiere_recuperacion,
        borrador=borrador,
        error=error,
    )


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto)

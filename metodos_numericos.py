#Todas las librerias utilizadas en el notebook
import sympy as sp
import numpy as np
from sympy.matrices.exceptions import NonInvertibleMatrixError
#Redondear que se usa en todos los metodos para presentacion de resultados y calculos 
def redondear(numero, decimales):
    """
    Permite redondear un número a la cantidad de decimales deseados.

    Args:
        numero (float): El numero que se desea redondear
        decimales (int): La cantidad de cifras decimales deseadas
    Returns:
        float : el número redondeado
    Example
        resultado = redondeado(3.14163, 3)
        print(resultado) #3.142
    """
    return round(numero, decimales)

# Truncar que se usa en casi todos los metodos para presentacion 
def truncar (numero, decimales):
    """
    Permite truncar un número a la cantida de decimales deseados

    Args:
        numero (float): El numero que se desea truncar
        decimales (int): La cantidad de cifras decimales deseadas

    Returns:
        float : el número truncado 

    Example 
        resultado = truncar(3.14163, 3)
        print (resultado) #3.141
    """
    factor = 10 **decimales
    return int(numero *factor)/factor

# Minimos cuadrados - con propiedad de logaritmos
def min_cuadrados_proy(puntos, func_str=None, decimales=6, metodo = "truncamiento", entradas=None, respuesta=None):
    """
    Permite ajustar un modelo minimizando la suma de los errores al cuadrado para pares ordeanos y funciones, al ser para el Dataframe
    ajusta el modelo lineal con varias variables.

    Args:
        puntos (list): puntos (list): La lista donde estan los puntos como pares ordenados.
        func_str (str): ingresa la forma que debe tener Ejm b*x^a
        decimales (int): Decimales mostrados en los coeficientes.
        metodo (str): "truncamiento" o "redondeo".
        entradas (list[str]): Columnas de variables para el ajuste con DataFrame.
        respuesta (str): Columna que se desea estimar en el DataFrame.

    Returns:
        tuple: (funcion_ajustada, error_original).
        np.ndarray: Intercepto y coeficientes en el orden de entradas para un
            DataFrame. Se conserva la precisión interna del ajuste.
        None: Si los datos son inválidos o no hay solución única.
    Example:
        puntos = [(1, 2), (2, 8), (3, 18)]
        resultado = min_cuadrados(puntos, "b*x**a", 4)
        coeficientes = min_cuadrados(df, entradas=["x1", "x2"], respuesta="y")
    """
    if metodo not in ("truncamiento", "redondeo"):
        print("Seleccione truncamiento o redondeo.")
        return None

    if type(decimales) is not int or not 0 <= decimales <= 15:
        print("Decimales debe ser un entero entre 0 y 15.")
        return None

    ajustar = truncar if metodo == "truncamiento" else redondear

    try:
        usar_dataframe = entradas is not None or respuesta is not None
        if usar_dataframe:
            if entradas is None or respuesta is None:
                print("Indique las columnas (variables) de entrada y de respuesta.")
                return None
            entradas = list(entradas)
            if not entradas or respuesta in entradas:
                print("Las columanas a predecir deben ser distintas a la de respuesta")
                return None
                
            tabla = puntos[[*entradas, respuesta]].dropna()
            variables = tabla[entradas].to_numpy(dtype=float)
            Y = tabla[respuesta].to_numpy(dtype=float)

            #Los valores 1 son los terminos independietes 
            X = np.column_stack((np.ones(len(tabla)), variables))
            if len(tabla) < X.shape[1] or not (np.isfinite(X).all() and np.isfinite(Y).all()):
                print("Se requiere suficinetes filas con datos finitos")
                return None
            if np.linalg.matrix_rank(X) < X.shape[1]:
                print("Las variables no permiten obtener coeficientes únicos")
                return None
            
            #Forma matricial de la msimas ecuaciones normales
            matriz = sp.Matrix(X.T @ X)
            termino = sp.Matrix(X.T @ Y)

        else: 
            datos = [(sp.sympify(str(xi)), sp.sympify(str(yi))) for xi, yi in puntos]
            if not datos or any(v.is_real is not True or v.is_finite is not True for par in datos for v in par):
                print("Debe ingresar los pares ordeenados de forma correcta y que sea finita")
                return None

            x, a, b, A = sp.symbols("x a b A")
            modelo = sp.sympify(func_str)

            if modelo == b * sp.exp(a * x):
                es_exp = True
                es_pot = False
                transformado = True

            elif modelo == b * x**a:
                es_exp = False
                es_pot = True
                transformado = True

            else:
                es_exp = False
                es_pot = False
                transformado = False
            if transformado:
                if any(yi <=0 for xi, yi in datos):
                    print("Se requiere que y sea mayor a 0 para calcular ln(y)")
                    return None
                if es_pot and any(xi <= 0 for xi, yi in datos):
                    print ("Igual x debe ser mayor a 0 para calcular ln(x)")
                    return None
                if len({xi for xi, yi in datos}) <2:
                    print("Debe haber al menos dos puntos de x con valores diferentes")
                    return None

                dat_aju = [(ajustar(xi if es_exp else sp.log(xi), decimales),ajustar(sp.log(yi), decimales))for xi, yi in datos]
                model_aj = A + a*x
                parametros = [A, a]

                if es_exp:
                    print("Transformación: ln(y) = A + a*x")
                else:
                    print("Transformación: ln(y) = A + a*ln(x)")
                print("A = ln(b); al terminar se recupera b = exp(A).")

            else:
                dat_aju = datos
                model_aj = modelo
                parametros = []
                for simbolo in modelo.free_symbols:
                    if simbolo != x:
                        parametros.append(simbolo)

            if not parametros or len(dat_aju) < len(parametros):
                print("Debe haber al menos tantos puntos como parámetros desconocidos.")
                return None

            if any(sp.diff(model_aj, p).free_symbols & set(parametros) for p in parametros):
                print("El modelo debe ser lineal en sus parámetros.")
                return None

            E_aju = sum((vi - model_aj.subs(x, ui))**2 for ui, vi in dat_aju)
            ecua = [sp.expand(sp.diff(E_aju, p) / 2) for p in parametros]
            matriz, termino = sp.linear_eq_to_matrix(ecua, parametros)

            if matriz.rank() < len(parametros):
                print("No existe una solución única para los coeficientes.")
                return None

            print("\nEcuaciones normales (coeficientes aproximados para mostrar):")
            for i in range(len(parametros)):
                texto = " + ".join(
                    f"({ajustar(matriz[i, j], decimales):.{decimales}f})*{p}"
                    for j, p in enumerate(parametros)
                )
                print(f"{texto} ≈ {ajustar(termino[i], decimales):.{decimales}f}")

        # Ambos ajustes resuelven el sistema con LU.
        valores = matriz.LUsolve(termino)

        if usar_dataframe:
            return np.array(valores, dtype=float).ravel()

        solucion = dict(zip(parametros, valores))

        if transformado:
            val_a = sp.Rational(str(ajustar(solucion[a], decimales)))
            valor_A = sp.Rational(str(ajustar(solucion[A], decimales)))
            valor_b = sp.Rational(str(ajustar(sp.exp(valor_A), decimales)))

            parametros_originales = {a: val_a, b: valor_b}
            print(f"\nln(b) = {ajustar(valor_A, decimales):.{decimales}f}")
        else:
            parametros_originales = solucion

        if any(
            v.is_real is not True or v.is_finite is not True
            for v in parametros_originales.values()
        ):
            print("No se pudo hallar una solución única.")
            return None

        func_aj = sp.collect(sp.expand(modelo.subs(parametros_originales)), x)
        error = 0

        for xi, yi in datos:
            val_est = ajustar(func_aj.subs(x, xi), decimales)
            diferencia = ajustar(yi - val_est, decimales)
            termino = ajustar(diferencia**2, decimales)
            error = ajustar(error + termino, decimales)

        print("\nParámetros del modelo original:")
        for p in sorted(parametros_originales, key=str):
            valor = ajustar(parametros_originales[p], decimales)
            print(f"{p} = {valor:.{decimales}f}")

        mostrada = modelo.subs({
            p: sp.Float(str(ajustar(v, decimales)))
            for p, v in parametros_originales.items()
        })
        print(f"f(x) ≈ {sp.collect(sp.expand(mostrada), x)}")

        if transformado:
            error_ln = sp.Rational(str(ajustar(E_aju.subs(solucion), decimales)))
            print(f"Error logarítmico E_ln ≈ {ajustar(error_ln, decimales):.{decimales}f}")

        print(f"Error original E_y ≈ {ajustar(error, decimales):.{decimales}f}")
        return func_aj, error

    except NonInvertibleMatrixError:
        print("El sistema de ecuaciones normales es singular.")
        return None
    except (sp.SympifyError, KeyError, ValueError, TypeError, AttributeError,
            ZeroDivisionError, OverflowError, NotImplementedError) as fallo:
        print("Error durante el cálculo:", fallo)
        return None
                
#Met general para splines cubicos
def calcular_spline(puntos, decimales, metodo, frontera,B0 = None, Bn =None):
    """
    Permite calcular cualquier tipo de spline, sea frontera natural o condicionada, se resuelve el sistema de ecuciones 
    y se construye la funciona  a trozos

    Args:
        puntos (list): puntos (list): La lista donde estan los puntos como pares ordenados, se lod ordena en ordena para que funcione
        decimales (int): Decimales mostrados en los coeficientes.
        metodo (str): "truncamiento" o "redondeo".
        frontera (str): "natural" o "condicionada".
        B0 (numero o None): Derivada en el extremo izquierdo.
        Bn (numero o None): Derivada en el extremo derecho.
    
    Returns:
        sp.Piecewise: Spline como funcion a trozos.
        None: Si los datos son inválidos o ocurre un error.
    """
    if metodo == "truncamiento":
        ajustar = truncar
    elif metodo == "redondeo":
        ajustar = redondear
    else:
        print("Ingresa truncamiento o redondeo.")
        return None
        
    if type(decimales) is not int or decimales < 0:
        print("Decimales deben ser entero mayor o igual a 0.")
        return None

    if not puntos or len(puntos)<2:
        print("Ingresar al menos dos puntos.")
        return None
    try:
        datos = [(sp.sympify(str(a)), (sp.sympify(str(b)))) for a,b in puntos]
        datos.sort(key=lambda punto: punto[0])

        nodos = [a for a, b in datos]
        a = [b for a, b in datos]

        if len(set(nodos)) != len(nodos):
            print("Las coordenadas en x deben ser diferentes.")
            return None

        n = len(datos) - 1
        h = [nodos[i + 1] - nodos[i] for i in range(n)]
        alfa = [0] * (n + 1)

        #Val auxiliares para resolver el SE
        am = [0] * (n + 1)
        el = [0] * (n + 1)
        ia = [0] * (n + 1)

        #Coef polinomios
        c = [0] * (n + 1)
        b = [0] * n
        d = [0] * n

        for i in range(1, n):
            alfa[i] = (3 * (a[i + 1] - a[i]) / h[i]- 3 * (a[i] - a[i - 1]) / h[i - 1])

        if frontera == "natural":
            am[0] = 1
        else:
            if B0 is None or Bn is None:
                print("Ingrese los valores de B_0 y B_n.")
                return None
            B0 = sp.sympify(str(B0))
            Bn = sp.sympify(str(Bn))

            alfa[0] = 3 * (a[1] - a[0]) / h[0] - 3 * B0
            alfa[n] = 3 * Bn - 3 * (a[n] - a[n - 1]) / h[n - 1]
            am[0] = 2 * h[0]
            el[0] = h[0] / am[0]
            ia[0] = alfa[0] / am[0]
        for i in range(1, n):
            am[i] = (2 * (nodos[i + 1] - nodos[i - 1])- h[i - 1] * el[i - 1])
            el[i] = h[i] / am[i]
            ia[i] = (alfa[i] - h[i - 1] * ia[i - 1]) / am[i]

        if frontera =="natural":
            am[n] = 1
            ia[n] = 0
            c[n] = 0
        else:
            am[n] = h[n - 1] * (2 - el[n - 1])
            ia[n] = (alfa[n] - h[n - 1] * ia[n - 1]) / am[n]
            c[n] = ia[n]
        for j in range(n-1, -1, -1):
            c[j] = ia[j] - el[j] * c[j+1]
            b[j] = ((a[j+1] - a[j]) / h[j] - h[j] * (c[j+1] + 2 * c[j])/3)
            d[j] = (c[j + 1] - c[j]) / (3 * h[j])

        x = sp.Symbol("x")
        tramos = []
        print(f"Spline cúbico con frontera {frontera}:")

        for j in range(n):
            base = x - nodos[j]
            polinomio = a[j] + b[j] * base + c[j] * base**2 + d[j] * base**3
            Sj = sp.collect(sp.expand(polinomio), x)
            
            #Def intervalor de uso
            intervalo = sp.And(x >= nodos[j], x <= nodos[j + 1])
            
            tramos.append((Sj, intervalo))
            aj = ajustar(a[j], decimales)
            bj = ajustar(b[j], decimales)
            cj = ajustar(c[j], decimales)
            dj = ajustar(d[j], decimales)

            print(f"\nSpline S_{j}, intervalo [{nodos[j]}, {nodos[j + 1]}]")
            print(f"Coeficientes de la forma con ({base}):")
            print(f"a_{j} = {aj:.{decimales}f} | b_{j} = {bj:.{decimales}f} | c_{j} = {cj:.{decimales}f} | d_{j} = {dj:.{decimales}f}")

            terminos = []
            for k in range(3, -1, -1):
                coef = Sj.coeff(x, k)
                coef = ajustar(coef, decimales)

                if coef == 0:
                    continue

                potencia = f"*{x**k}" if k > 0 else ""
                terminos.append(f"{coef:.{decimales}f}{potencia}")
            texto = " + ".join(terminos).replace(" + -", " - ") or "0"

            print(f"S_{j}(x) ≈ {texto}")

        return sp.Piecewise(*tramos)
    except (sp.SympifyError, ValueError, TypeError, ZeroDivisionError, OverflowError) as fallo:
        print("Error durante el cálculo:", fallo)
        return None

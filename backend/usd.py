colors = {
    "Running": (0.1, 0.8, 0.5),
    "Critical": (1, 0.1, 0.1),
    "Warning": (1, 0.7, 0.1),
    "Offline": (0.6, 0.3, 1),
    "Stopped": (0.4, 0.4, 0.4),
    "Maintenance": (0.2, 0.5, 1),
}


def export(machines):
    s = '#usda 1.0\n(\n defaultPrim = "World"\n metersPerUnit = 1\n upAxis = "Y"\n)\ndef Xform "World" {\n def Xform "Factory" {\n'
    for i, m in enumerate(machines):
        if i % 3 == 0:
            s += f'def Xform "{m["line"]}" {{\n'
        s += f'''def Cube "{m["id"].replace("-", "_")}" {{
 double size = 1
 double3 xformOp:translate = {(i % 3 * 4, 1, i // 3 * 4)}
 double3 xformOp:scale = (3,2,2)
 uniform token[] xformOpOrder = ["xformOp:translate","xformOp:scale"]
 color3f[] primvars:displayColor = [{colors[m["state"]]}]
 custom string status = "{m["state"]}"
 custom string machineId = "{m["id"]}"
 custom float temperature = {m["temp"]}
}}
'''
        if i % 3 == 2:
            s += "}\n"
    return s + "}\n}\n"

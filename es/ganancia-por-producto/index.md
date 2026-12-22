---
gerar: sim
lingua: es
original: lucro-por-produto
titulo: Panel de ganancia por producto desde las facturas | GenesisKore
titulo_curto: Panel de ganancia por producto | GenesisKore
descricao: Panel que lee el XML de las notas fiscales de venta y de compra y muestra la ganancia por producto, cliente, vendedor y canal, sin carga manual. Hecho a medida.
etiqueta: Panel financiero
trilha: Ganancia por producto
servico: Panel de ganancia por producto a partir de las notas fiscales
tipo_servico: Panel financiero a medida
publico: Pequeñas y medianas empresas que facturan desde unos R$ 150 mil al mes
atualizado: 2026-12-22
---

# Panel de ganancia por producto, cliente y canal, leído de las notas fiscales

GenesisKore, de São Paulo, Brasil, construye paneles financieros a medida que leen el XML de las notas fiscales (las facturas electrónicas brasileñas) de venta y de compra y muestran la ganancia de cada producto, cliente, vendedor y canal, sin que nadie cargue nada. Para una empresa de alimentos, el panel muestra la ganancia de cada venta por producto y punto de venta. Funciona con Bling, Omie, Tiny (ERP muy usados en Brasil) o el emisor que la empresa ya usa.

## Por qué el informe del ERP no muestra la ganancia de verdad

El ERP sabe cuánto vendió usted. Para saber cuánto quedó, el costo tiene que venir junto, y suele estar disperso:

- el costo de compra está en la nota fiscal del proveedor, a veces con otro código para el mismo producto;
- el flete está en el CT-e (el documento electrónico de transporte) de la transportadora;
- la bonificación y el descuento se acordaron por fuera;
- el mismo producto aparece en caja y en unidad, como si fueran dos.

Juntar eso a mano, todas las semanas, es el trabajo que el panel le saca al equipo.

## Cómo funciona

1. **Lee el XML** de la NF-e (la nota fiscal de productos), del CT-e y de la NFS-e (la nota fiscal de servicios). La nota ya viene completa y firmada, así que no hay formulario que alguien tenga que llenar.
2. **Entiende el sentido de cada nota** por el CNPJ (el número de registro fiscal de la empresa): si la empresa la emitió, es venta; si la recibió, es compra.
3. **Junta lo que es igual:** el mismo producto en caja y en unidad, y el mismo documento en XML y en PDF.
4. **Vincula cada número con la nota de origen.** Al hacer clic en la ganancia de un producto, aparecen las notas que formaron ese número.
5. **Convierte las cuotas de la nota** en cuentas a cobrar y a pagar, y de ahí sale la caja de los próximos meses.

El documento que llega sin XML entra marcado para revisar y solo cuenta después de que alguien lo confirma.

## Lo que usted ve

- Ganancia por producto, cliente, vendedor, canal y punto de venta.
- Los productos que venden bien y dejan poco, y los que venden poco y dejan mucho.
- La caja de los próximos meses, a partir de lo que ya está facturado.
- Aviso cuando una venta sale por debajo del margen mínimo.

El panel se abre en el navegador y en el celular, y cada persona ve solo lo que su función pide.

## ¿Panel o consultoría?

El panel es sistema: junta los números y los muestra, todos los días, sin trabajo manual. Si lo que falta es decidir qué hacer con ellos (qué producto cortar, con qué cliente renegociar, cómo armar el plan de cuentas para cerrar el mes), quien entra es la [consultoría financiera](/es/consultoria-financiera/). Quien hace el diagnóstico se sienta a la mesa con quien construye el sistema, y cada uno se contrata por separado.

## Preguntas

### ¿Necesito Power BI para tener un panel de ganancia por producto?
No. El panel se hace a medida y se abre en el navegador y en el celular. Si la empresa ya usa Power BI, los datos también pueden ir a él.

### ¿Se puede tener la ganancia por producto si solo tengo el PDF de la nota?
El PDF (el DANFE) no es la nota, es su impresión. La clave de 44 dígitos impresa en él permite encontrar el XML.

### ¿El panel de ganancia por producto calcula impuestos?
Lee el impuesto que ya está en la nota, incluidos los campos del IBS y de la CBS (los nuevos tributos al consumo de la reforma tributaria brasileña). La regla tributaria y la liquidación siguen con su contador.

### ¿Cuánto tiempo lleva que el panel de ganancia por producto quede listo?
Depende de lo que se va a hacer, y el plazo viene escrito en la propuesta. La primera parte que entra en uso casi siempre es el propio panel de margen, porque no cambia la rutina del equipo.

## ¿Quiere ver la ganancia de cada producto?

Cuente cómo descubre hoy cuánto queda de cada venta. La conversación no cuesta nada.

[Quiero conversar](/es/conversar/)

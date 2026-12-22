---
gerar: sim
lingua: en
original: lucro-por-produto
titulo: Profit per product dashboard read from invoices | GenesisKore
titulo_curto: Profit per product dashboard | GenesisKore
descricao: Dashboard that reads the XML of sales and purchase invoices and shows profit per product, customer, salesperson and channel, with no typing. Custom-built.
etiqueta: Financial dashboard
trilha: Profit per product
servico: Profit per product dashboard built from invoices
tipo_servico: Custom financial dashboard
publico: Small and mid-sized companies with revenue from about R$ 150 thousand per month
atualizado: 2026-12-22
---

# Dashboard of profit per product, customer and channel, read from the invoices

GenesisKore, based in São Paulo, Brazil, builds custom financial dashboards that read the XML of sales and purchase notas fiscais (the Brazilian electronic invoices) and show the profit of each product, customer, salesperson and channel, with nobody typing anything. For a food company, the dashboard shows the profit of each sale by product and point of sale. It works with Bling, Omie, Tiny (ERPs widely used in Brazil) or the invoicing software the company already uses.

## Why the ERP report does not show the real profit

The ERP knows how much you sold. To know how much was left, the cost has to come along, and it tends to be scattered:

- the purchase cost is on the supplier's invoice, sometimes with a different code for the same product;
- the freight is on the carrier's CT-e (the Brazilian electronic freight document);
- the free-goods bonus and the discount were agreed on the side;
- the same product shows up by the case and by the unit, as if it were two.

Putting this together by hand, every week, is the work the dashboard takes off the team.

## How it works

1. **It reads the XML** of the NF-e (the invoice for goods), the CT-e and the NFS-e (the invoice for services). The invoice already comes filled in and signed, so there is no form for anyone to complete.
2. **It understands the direction of each invoice** by the CNPJ (the Brazilian company tax ID): if the company issued it, it is a sale; if it received it, it is a purchase.
3. **It merges what is the same:** the same product by the case and by the unit, and the same document in XML and in PDF.
4. **It ties each number to the invoice it came from.** Click on a product's profit and the invoices that made up that number appear.
5. **It turns the invoice's installments** into accounts receivable and payable, and from there comes the cash position for the coming months.

A document that arrives without XML goes in flagged for checking and only counts after someone confirms it.

## What you see

- Profit per product, customer, salesperson, channel and point of sale.
- The products that sell well and earn little, and the ones that sell little and earn a lot.
- The cash position for the coming months, based on what has already been invoiced.
- An alert when a sale goes out below the minimum margin.

The dashboard opens in the browser and on a phone, and each person sees only what their role calls for.

## Dashboard or consulting?

The dashboard is a system: it gathers the numbers and shows them, every day, with no manual work. If what is missing is deciding what to do with them (which product to cut, which customer to renegotiate with, how to set up the chart of accounts to close the month), that is a job for [financial consulting](/en/financial-consulting/). Whoever does the diagnosis sits at the table with whoever builds the system, and each one is hired separately.

## Questions

### Do I need Power BI to have a profit per product dashboard?
No. The dashboard is custom-built and opens in the browser and on a phone. If the company already uses Power BI, the data can go there too.

### Can I get profit per product if I only have the PDF of the invoice?
The PDF (called the DANFE) is not the invoice, it is a printout of it. The 44-digit key printed on it makes it possible to find the XML.

### Does the profit per product dashboard calculate taxes?
It reads the tax that is already on the invoice, including the fields for IBS and CBS, the new taxes of the Brazilian tax reform. Tax rules and tax filing stay with your accountant.

### How long does it take for the profit per product dashboard to be ready?
It depends on what will be built, and the timeline comes written in the proposal. The first part to go into use is almost always the margin dashboard itself, because it does not change the team's routine.

## Want to see the profit of each product?

Tell us how you find out today how much is left from each sale. The conversation costs nothing.

[Talk to us](/en/talk/)

from reportlab.pdfgen import canvas

def generate_pdf(algorithm, source, destination, path, cost):
    pdf = canvas.Canvas("routing_report.pdf")
    pdf.drawString(50, 800, "Routing Simulation Report")
    pdf.drawString(50, 770, f"Algorithm: {algorithm}")
    pdf.drawString(50, 750, f"Source: {source}")
    pdf.drawString(50, 730, f"Destination: {destination}")

    if path:
        pdf.drawString(50, 710, f"Path: {' -> '.join(path)}")
        pdf.drawString(50, 690, f"Cost: {cost}")

    pdf.save()

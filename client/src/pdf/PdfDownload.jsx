import { PDFDownloadLink } from "@react-pdf/renderer";
import { PDFDocument } from "./PdfFile";

// Se carga bajo demanda (React.lazy) para no incluir @react-pdf en el bundle inicial
export default function PdfDownload({ data, fileName, children }) {
  return (
    <PDFDownloadLink document={<PDFDocument data={data} />} fileName={fileName}>
      {children}
    </PDFDownloadLink>
  );
}

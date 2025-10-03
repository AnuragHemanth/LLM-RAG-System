import PdfUpload from "./pdfUpload";
import PdfList from "./pdfList";

const Sidebar = ({ uploadedPDFs, setUploadedPDFs, selectedLLM }) => {
  return (
    <div className="sidebar w-80 p-4 flex flex-col">
      <h2 className="text-title-sm font-semibold mb-4 text-perplexity-600 dark:text-perplexity-400">
        {selectedLLM === "company"
          ? "Company Documents"
          : "Women Empowerment Documents"}
      </h2>

      <PdfUpload setUploadedPDFs={setUploadedPDFs} selectedLLM={selectedLLM} />

      <PdfList uploadedPDFs={uploadedPDFs} setUploadedPDFs={setUploadedPDFs} />
    </div>
  );
};

export default Sidebar;

console.log("Miles Reconciliation JS Loaded");

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("uploadForm");
    const message = document.getElementById("message");

    if (!form) {
        console.error("Form not found. Check your HTML id.");
        return;
    }

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        console.log("Form submitted");

        const dealFile = document.getElementById("dealFile").files[0];
        const tradeFile = document.getElementById("tradeFile").files[0];

        // If you DO NOT have date input in HTML,
        // this will automatically use today's date
        let queryDateInput = document.getElementById("queryDate");
        let queryDate;

        if (queryDateInput) {
            queryDate = queryDateInput.value;
        } else {
            const today = new Date();
            queryDate = today.toISOString().split("T")[0];
        }

        if (!dealFile || !tradeFile) {
            message.innerText = "Please upload both files.";
            return;
        }

        const formData = new FormData();
        formData.append("deal_file", dealFile);
        formData.append("trade_file", tradeFile);

        try {
            message.innerText = "Generating report... Please wait.";

            const response = await fetch(
                `http://192.168.40.87/api/v1/miles/deal_allocation/deal_report?query_date=${queryDate}`,
                {
                    method: "POST",
                    body: formData
                }
            );

            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(errorText || "Server error");
            }

            const blob = await response.blob();

            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = downloadUrl;
            a.download = "Deal_Report.xlsx";

            document.body.appendChild(a);
            a.click();

            window.URL.revokeObjectURL(downloadUrl);
            a.remove();

            message.innerText = "Report downloaded successfully!";
        }
        catch (error) {
            console.error("Error:", error);
            message.innerText = "Error: " + error.message;
        }
    });

});


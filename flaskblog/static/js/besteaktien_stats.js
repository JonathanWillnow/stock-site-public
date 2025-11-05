/**
 * BAQS Dashboard JavaScript
 * This file contains the code for the BAQS stock statistics dashboard table.
 * It uses the Tabulator library to create an interactive data table.
 */

/**
 * Formats numeric values as percentages for display in the table
 *
 * @param {Object} cell - The Tabulator cell component
 * @param {Object} formatterParams - Additional parameters for the formatter
 * @returns {String} Formatted percentage string with % symbol
 */
function percentageFormatter(cell, formatterParams) {
  let value = cell.getValue();

  // Handle null, undefined, or invalid values
  if (value === null || value === undefined || isNaN(value)) {
    return "-"; // Return a dash for empty/invalid cells
  }

  // Convert decimal to percentage (e.g., 0.15 → 15.0%) and round to 1 decimal place
  let percentValue = (value * 100).toFixed(1);
  return `${percentValue}%`;
}

/**
 * Initialize the Tabulator table with stock data
 * The table displays various financial metrics and allows for sorting and filtering
 *
 * @var {Tabulator} table - The Tabulator instance for the stock data
 */
var table = new Tabulator("#example-table", {
  // Table pagination settings
  pagination: "local",       // Use client-side pagination
  paginationSize: 20,        // Show 20 rows per page

  // Table layout and appearance
  layout: "fitColumns",      // Automatically size columns to fit the table width
  tooltips: true,            // Show tooltips when hovering over cells
  // Column definitions for the table
  columns: [
    // Chart button column - links to aktien.guide for detailed charts
    {
      title: "",
      field: "Button",
      width: 50,
      headerSort: false,
      tooltip: "Klick für den Chart",
      formatter: function (cell) {
        // Create a button with an icon that links to the stock chart
        return `
                  <button class="cust_but" onclick="window.location.href='https://aktien.guide/isin/aktien/${cell.getRow().getData().ISIN}?afmc=besteaktien'">
                      <img class="chart-icon" src="/static/pics/aktienguide_logo.png">
                  </button>
              `;
      }
    },
    // Ticker column - clickable link to stock detail page
    {
        title: "Ticker",
        field: "Ticker",
        width: 125,
        tooltip: "Aktien-Ticker",
        headerFilter: "input",
        headerFilterPlaceholder: "Suche Ticker",
        formatter: "link",
        formatterParams: {
            labelField: "Ticker", // Text to display in the link
            urlPrefix: "/",       // Base URL prefix
            target: "_self",      // Open in same tab
        },
        cellClick: function (_, cell) {
            // Navigate to stock detail page when clicked
            const ticker = cell.getValue();
            window.location.href = `/${ticker}`;
        },
    },
    // Basic company information columns with search filters
    {
        title: "Name",
        field: "name",
        width: 200,
        tooltip: "Name der Aktie",
        headerFilter: "input",
        headerFilterPlaceholder: "Suche Name"
    },
    {
        title: "Industrie",
        field: "industry",
        width: 125,
        tooltip: "Industrie in welcher das Unternehmen tätig ist",
        headerFilter: "input",
        headerFilterPlaceholder: "Suche Industrie"
    },
    {
        title: "Land",
        field: "country",
        width: 125,
        tooltip: "Land in dem das Unternehmen gelistet ist",
        headerFilter: "input",
        headerFilterPlaceholder: "Suche Land"
    },

    // BAQS Score column with color-coding (green for high scores, red for low scores)
    {
      title: "BAQS",
      field: "BAQS",
      width: 100,
      tooltip: "Der aktuelle BAQS Score",
      formatter: function (cell) {
        let value = cell.getValue();
        // Color-code based on score value
        let color = value >= 9 ? "green" : (value <= 5 ? "red" : "black");
        return `<span style="font-weight: bold; color: ${color};">${value}</span>`;
      }
    },
    // Valuation metrics
    { title: "EV/EBITDA", field: "Enterprise Value/EBITDA", width: 125, tooltip: "Enterprise Value / EBITDA Ratio" },
    { title: "EV/Revenue", field: "Enterprise Value/Revenue", width: 125, tooltip: "Enterprise Value / Revenue Ratio" },
    { title: "PEG", field: "PEG", width: 125, tooltip: "Price/Earnings to Growth" },
    { title: "P/B (mrq)", field: "Price/Book (mrq)", width: 125, tooltip: "Price to Book Ratio (most recent quarter)" },
    { title: "P/S (ttm)", field: "Price/Sales (ttm)", width: 125, tooltip: "Price to Sales Ratio (trailing twelve months)" },

    // Price-to-earnings metrics
    { title: "KGV f.", field: "Forward P/E", width: 125, tooltip: "Nach vorne blickendes KGV (Kurs-Gewinn-Verhältniss)" },
    { title: "KGV ttm", field: "Trailing P/E", width: 125, tooltip: "KGV der letzten 12 Monate" },
    { title: "5y\u2300 KGV", field: "five_y_kgv", width: 125, tooltip: "5-Jahres durchschnittliches KGV (Kurs-Gewinn-Verhältniss)" },

    // Financial health metrics
    { title: "D/E", field: "debtToEquity", width: 125, tooltip: "Verhältniss Schulden zu Eigenkapital" },

    // Profitability metrics (displayed as percentages)
    { title: "ROA", field: "returnOnAssets", width: 125, tooltip: "Return on Assets", formatter: percentageFormatter },
    { title: "ROE", field: "returnOnEquity", width: 125, tooltip: "Return on Equity", formatter: percentageFormatter },
    { title: "Bruttomarge", field: "grossMargins", width: 125, tooltip: "Bruttomarge", formatter: percentageFormatter },
    { title: "EBITDA-Marge", field: "ebitdaMargins", width: 125, tooltip: "EBITDA Profit Marge", formatter: percentageFormatter },
    { title: "Op. Marge", field: "operatingMargins", width: 125, tooltip: "Operating Profit Marge", formatter: percentageFormatter },

    // Dividend metrics (displayed as percentages)
    { title: "Dividende", field: "dividendYield", width: 125, tooltip: "Dividendenrendite in Prozent", formatter: percentageFormatter },
    { title: "Auszahlung", field: "payoutRatio", width: 125, tooltip: "Auszahlungsquote der Dividende", formatter: percentageFormatter },
    { title: "5y\u2300 Dividende", field: "fiveYearAvgDividendYield", width: 125, tooltip: "5-Jahres durchschnittliche Dividendenrendite", formatter: percentageFormatter },
    { title: "\u0394 Div", field: "div_growth", width: 125, tooltip: "Wachstum der Dividende", formatter: percentageFormatter },
    // Performance visualization with bar chart
    {
      title: "2 Jahres Perf.",
      field: "2y_performance",
      width: 125,
      tooltip: "Performance der letzten zwei Jahre",
      formatter: function (cell) {
        let value = cell.getValue();
        // Use gold for positive performance, red for negative
        let barColor = value < 0 ? "red" : "gold";

        // Create a visual bar chart with the percentage value
        return `
                     <div style="position: relative; height: 100%; width: 100%; display: flex; align-items: center; justify-content: center;">
                         <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 14px; font-weight: bold; color: black; z-index: 2;">
                             ${value}%
                        </div>
                         <div style="background: lightgray; height: 100%; width: 100%; border-radius: 3px; overflow: hidden;">
                             <div style="background: ${barColor}; width: ${Math.abs(value)}%; height: 100%;"></div>
                         </div>
                     </div>`;
      }
    },

    // BAQS change indicator
    {
      title: "Delta BAQS",
      field: "deltaBAQS",
      width: 125,
      tooltip: "Veränderungen im BAQS Score zum letzten Rating"
    },
  ],

  // Data source - populated from the Flask template
  data: tableData
});

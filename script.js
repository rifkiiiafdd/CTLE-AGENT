document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('ctle-form');
    const resultsCard = document.getElementById('results-card');

    // Form Inputs
    const fNyquistInput = document.getElementById('f_nyquist');
    const unitFNyquistSelect = document.getElementById('unit_f_nyquist');

    const fZeroInput = document.getElementById('f_zero');
    const unitFZeroSelect = document.getElementById('unit_f_zero');

    const cLInput = document.getElementById('c_l');
    const unitCLSelect = document.getElementById('unit_c_l');

    const aAcInput = document.getElementById('a_ac');
    const aDcInput = document.getElementById('a_dc');
    const factor1Input = document.getElementById('factor_1');

    // New Sizing Inputs
    const targetGmidInput = document.getElementById('target_gmid');
    const vdsValInput = document.getElementById('vds_val');
    const vsbValInput = document.getElementById('vsb_val');

    // UI Result Targets
    const valRd = document.getElementById('val_rd');
    const rawRd = document.getElementById('raw_rd');
    const valGm = document.getElementById('val_gm');
    const rawGm = document.getElementById('raw_gm');
    const valRs = document.getElementById('val_rs');
    const rawRs = document.getElementById('raw_rs');
    const valCs = document.getElementById('val_cs');
    const rawCs = document.getElementById('raw_cs');

    // Intermediate design values targets
    const valAvDb = document.getElementById('val_av_db');
    const valAvRatio = document.getElementById('val_av_ratio');
    const valAdcStageDb = document.getElementById('val_adc_stage_db');
    const valAdcStageRatio = document.getElementById('val_adc_stage_ratio');
    const valFp2 = document.getElementById('val_fp2');

    // Transistor Sizing UI Targets
    const valId = document.getElementById('val_id');
    const valL = document.getElementById('val_L');
    const valFT = document.getElementById('val_fT');
    const valJd = document.getElementById('val_Jd');
    const valW = document.getElementById('val_W');
    const sizingWarning = document.getElementById('sizing-warning');

    // Form submission handler invoking Flask API backend
    form.addEventListener('submit', (e) => {
        e.preventDefault();

        // 1. Gather inputs and convert to base units
        const fNyquist = parseFloat(fNyquistInput.value) * parseFloat(unitFNyquistSelect.value);
        const fZero = parseFloat(fZeroInput.value) * parseFloat(unitFZeroSelect.value);
        const cL = parseFloat(cLInput.value) * parseFloat(unitCLSelect.value);
        const aAcTotal = parseFloat(aAcInput.value); // in dB
        const aDcTotal = parseFloat(aDcInput.value); // in dB
        const factor1 = parseFloat(factor1Input.value);

        const targetGmid = parseFloat(targetGmidInput.value);
        const vdsVal = parseFloat(vdsValInput.value);
        const vsbVal = parseFloat(vsbValInput.value);

        // Validation: AC gain must be greater than DC gain for positive boost
        if (aAcTotal <= aDcTotal) {
            alert("Error: Total AC Gain (A_AC) must be greater than Total DC Gain (A_DC) for a functional CTLE (equalizer boosting).");
            return;
        }

        // Prepare request body
        const reqData = {
            f_nyquist: fNyquist,
            f_zero: fZero,
            c_l: cL,
            a_ac: aAcTotal,
            a_dc: aDcTotal,
            factor_1: factor1,
            target_gmid: targetGmid,
            vds_val: vdsVal,
            vsb_val: vsbVal
        };

        // 2. Fetch calculations and sizing from Flask Backend API
        fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(reqData)
        })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    alert("Calculation Failed:\n" + data.message);
                    return;
                }

                // 3. Output formatting & rendering
                animateResultsReveal();

                // Output Component values
                valRd.textContent = formatEngineering(data.rD, 'resistance');
                rawRd.textContent = `${data.rD.toExponential(3)} Ω`;

                valGm.textContent = formatEngineering(data.gM, 'transconductance');
                rawGm.textContent = `${data.gM.toExponential(3)} S`;

                valRs.textContent = formatEngineering(data.rS, 'resistance');
                rawRs.textContent = `${data.rS.toExponential(3)} Ω`;

                valCs.textContent = formatEngineering(data.cS, 'capacitance');
                rawCs.textContent = `${data.cS.toExponential(3)} F`;

                // Output helper / intermediate values
                valAvDb.textContent = `${data.aAcStageDb.toFixed(2)} dB`;
                valAvRatio.textContent = data.aAvStage.toFixed(3);
                valAdcStageDb.textContent = `${data.aDcStageDb.toFixed(2)} dB`;
                valAdcStageRatio.textContent = data.aDcStage.toFixed(3);
                valFp2.textContent = formatEngineering(data.fP2, 'frequency');

                // Output Transistor sizing values
                valId.textContent = formatEngineering(data.iD, 'current');
                valL.textContent = `${data.selected_L.toFixed(3)} µm`;
                valFT.textContent = formatEngineering(data.selected_fT, 'frequency');

                // Convert Jd (ID_W) to uA/um (if in A/um from lookup, multiply by 1e6)
                const jdMicro = data.selected_Jd * 1e6;
                valJd.textContent = `${jdMicro.toFixed(3)} µA/µm`;

                valW.textContent = `${data.w_val.toFixed(3)} µm`;

                // Display warnings if any
                if (data.message && data.message !== "Sizing successful") {
                    sizingWarning.textContent = "⚠️ " + data.message;
                } else {
                    sizingWarning.textContent = "";
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert("An error occurred during calculation. Make sure your Python Flask backend is running.");
            });
    });

    function animateResultsReveal() {
        resultsCard.classList.remove('disabled');
        resultsCard.style.transform = 'scale(0.98)';
        setTimeout(() => {
            resultsCard.style.transform = 'scale(1)';
        }, 150);
    }

    function formatEngineering(value, unitType) {
        if (isNaN(value) || !isFinite(value)) return "-";

        const prefixes = [
            { value: 1e12, symbol: 'T' },
            { value: 1e9, symbol: 'G' },
            { value: 1e6, symbol: 'M' },
            { value: 1e3, symbol: 'k' },
            { value: 1, symbol: '' },
            { value: 1e-3, symbol: 'm' },
            { value: 1e-6, symbol: 'µ' },
            { value: 1e-9, symbol: 'n' },
            { value: 1e-12, symbol: 'p' },
            { value: 1e-15, symbol: 'f' }
        ];

        let baseUnit = '';
        if (unitType === 'resistance') baseUnit = 'Ω';
        else if (unitType === 'frequency') baseUnit = 'Hz';
        else if (unitType === 'capacitance') baseUnit = 'F';
        else if (unitType === 'transconductance') baseUnit = 'S';
        else if (unitType === 'current') baseUnit = 'A';

        // Check if value is very small or zero
        if (Math.abs(value) < 1e-18) return `0 ${baseUnit}`;

        for (const prefix of prefixes) {
            if (Math.abs(value) >= prefix.value) {
                const scaled = value / prefix.value;
                return `${scaled.toFixed(3)} ${prefix.symbol}${baseUnit}`;
            }
        }

        // If it's smaller than the smallest prefix (1e-15) but still significant
        const lastPrefix = prefixes[prefixes.length - 1];
        if (Math.abs(value) < lastPrefix.value) {
            const scaled = value / lastPrefix.value;
            return `${scaled.toFixed(3)} ${lastPrefix.symbol}${baseUnit}`;
        }

        return `${value.toExponential(3)} ${baseUnit}`;
    }
});

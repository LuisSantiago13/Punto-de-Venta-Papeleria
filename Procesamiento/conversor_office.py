from pathlib import Path

import pythoncom
import win32com.client


class ConversorOffice:

    FORMATOS_WORD = {
        ".doc", ".docx", ".docm", ".rtf"
    }

    FORMATOS_EXCEL = {
        ".xls", ".xlsx", ".xlsm", ".xlsb"
    }

    FORMATOS_POWERPOINT = {
        ".ppt", ".pptx", ".pptm"
    }

    # ==========================================
    # CONVERTIR DOCUMENTO
    # ==========================================

    def convertir(self, origen, destino):

        origen = Path(origen).resolve()
        destino = Path(destino).resolve()

        if not origen.is_file():
            raise FileNotFoundError(
                f"No existe el archivo: {origen}"
            )

        if destino.suffix.lower() != ".pdf":
            raise ValueError(
                "El destino debe ser un PDF."
            )

        destino.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        extension = origen.suffix.lower()

        pythoncom.CoInitialize()

        try:

            if extension in self.FORMATOS_WORD:

                self.convertir_word(
                    origen, destino
                )

            elif extension in self.FORMATOS_EXCEL:

                self.convertir_excel(
                    origen, destino
                )

            elif extension in self.FORMATOS_POWERPOINT:

                self.convertir_powerpoint(
                    origen, destino
                )

            else:

                raise ValueError(
                    f"Formato no compatible: {extension}"
                )

            if (
                not destino.exists()
                or destino.stat().st_size == 0
            ):

                raise RuntimeError(
                    "Office no genero el PDF."
                )

            return str(destino)

        finally:

            pythoncom.CoUninitialize()

    # ==========================================
    # WORD
    # ==========================================

    def convertir_word(self, origen, destino):

        aplicacion = None
        documento = None

        try:

            aplicacion = win32com.client.DispatchEx(
                "Word.Application"
            )

            aplicacion.Visible = False
            aplicacion.DisplayAlerts = 0

            # Deshabilitar macros
            aplicacion.AutomationSecurity = 3

            aplicacion.Options.UpdateLinksAtOpen = False

            documento = aplicacion.Documents.Open(
                FileName=str(origen),
                ReadOnly=True,
                AddToRecentFiles=False,
                ConfirmConversions=False,
                Visible=False
            )

            documento.ExportAsFixedFormat(
                OutputFileName=str(destino),
                ExportFormat=17,
                OpenAfterExport=False,
                OptimizeFor=0
            )

        finally:

            try:

                if documento is not None:
                    documento.Close(
                        SaveChanges=0
                    )

            finally:

                if aplicacion is not None:
                    aplicacion.Quit(
                        SaveChanges=0
                    )

    # ==========================================
    # EXCEL
    # ==========================================

    def convertir_excel(self, origen, destino):

        aplicacion = None
        libro = None

        try:

            aplicacion = win32com.client.DispatchEx(
                "Excel.Application"
            )

            aplicacion.Visible = False
            aplicacion.DisplayAlerts = False
            aplicacion.EnableEvents = False
            aplicacion.AskToUpdateLinks = False

            # Deshabilitar macros
            aplicacion.AutomationSecurity = 3

            libro = aplicacion.Workbooks.Open(
                Filename=str(origen),
                UpdateLinks=0,
                ReadOnly=True,
                AddToMru=False,
                IgnoreReadOnlyRecommended=True
            )

            libro.ExportAsFixedFormat(
                Type=0,
                Filename=str(destino),
                Quality=0,
                IncludeDocProperties=True,
                IgnorePrintAreas=False,
                OpenAfterPublish=False
            )

        finally:

            try:

                if libro is not None:
                    libro.Close(
                        SaveChanges=False
                    )

            finally:

                if aplicacion is not None:
                    aplicacion.Quit()

    # ==========================================
    # POWERPOINT
    # ==========================================

    def convertir_powerpoint(
        self,
        origen,
        destino
    ):

        aplicacion = None
        presentacion = None

        try:

            aplicacion = win32com.client.DispatchEx(
                "PowerPoint.Application"
            )

            aplicacion.AutomationSecurity = 3

            presentacion = (
                aplicacion.Presentations.Open(
                    str(origen),
                    ReadOnly=True,
                    Untitled=False,
                    WithWindow=False
                )
            )

            # 32 = Formato PDF
            presentacion.SaveAs(
                str(destino),
                32
            )

        finally:

            try:

                if presentacion is not None:
                    presentacion.Close()

            finally:

                if aplicacion is not None:

                    # Evitar cerrar PowerPoint
                    # si el usuario tiene otros
                    # documentos abiertos.

                    if aplicacion.Presentations.Count == 0:
                        aplicacion.Quit()
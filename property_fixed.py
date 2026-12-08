from typing import List
import ast
import catboost as cb
from colorama import Fore
from datetime import datetime, timedelta
import en_core_web_sm
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from lob.base import BaseLOB
import numpy as np
import os
import pandas as pd
import re
import shap
import spacy
import traceback
from utils import calculate_time, convert_path_to_lib, save_sas_log, handle_error
lemmatizer = WordNetLemmatizer

class Property(BaseLOB):

    def get_lob_name(self) -> str:
        return "Property"

    def get_script_names(self) -> List[str]:
        return [
            "1 Combine Hours and Counts Data.sas",
            "2 Data Prep.sas",
            "4 Data Prep - CP.sas",
            "6 Import and Prep Python Output v2 Superfile Fixes.sas",
            "Keywords_lem.txt",
            "pa_regex.txt",
        ]

    def get_output_file_names(self) -> List[str]:
        return [
            "QlikAdjustments SAS_output.xlsx",
            "QlikSuperfile_output.xlsx",
        ]

    def initialize_variables_for_sas(self):
        if self.path_type == "local":
            self.propcurr = self.lib_path
            self.src = self.lib_path
        else:
            self.propcurr = convert_path_to_lib(self.lib_path)

            self.src = convert_path_to_lib(
                os.path.join(os.path.split(self.sas_scripts_path)[0], "Source")
            )
        self.home = "/ere/warehouse/homeowners"
        self.addrs = "/ere/local/shared/actuarial/Share/Claims/WPC/hrisaddr.xlsx"
        self.ESB = "/ere/warehouse/eriesecurebusiness"
        self.FSG = "/ere/warehouse/fivestar"
        self.UFX = "/ere/warehouse/ultraflex"
        self.UPP = "/ere/warehouse/ultrapackplus"

    def remove_string_special_characters(self, s):
        """
        Remove special characters and normalize text.
        Missing values are returned as empty strings so re.sub()
        never receives NaN or another non-string value.
        """
        if pd.isna(s):
            return ""

        if not isinstance(s, str):
            s = str(s)

        # Keep only letters and whitespace.
        stripped = re.sub(r"[^a-zA-Z\s]", " ", s)

        # Normalize whitespace and remove leading/trailing spaces.
        stripped = re.sub(r"\s+", " ", stripped).strip()

        return stripped.lower()

    def removeStopWords(self, txtIn):
        customList = []
        # Stopword removal
        stopWords = stopwords.words("english") + customList

        NSW = []
        for word in nltk.word_tokenize(txtIn):
            if word not in stopWords:
                # APPEND ON NON-STOP WORDS
                NSW.append(word)

        # JOIN WORDS IN LIST
        txtOut = " ".join(NSW)

        return txtOut

    """
    def combineAbbreviations(abbreviation_list, replacement, text):

        #This function will take a string of text, find all abbreviations of a word, and combine them into
        #the replacement word that is passed in. Ex. atty, aty will be combined to "attorney"

            #Input: list, string, string
            #Output: string (with replaced words)


        for word in abbreviation_list:
            text = re.sub(rf"\b{word}\b", replacement, text)

        return text
    """

    def nltk_lemmatizer(self, text):
        """
        This function will take a string (sentence) and lemmatize it

            Input: string
            Output: string
        """

        # Tokenize: Split the sentence into words
        word_list = nltk.word_tokenize(text)

        # Lemmatize list of words and join
        lemmatized_output = " ".join([lemmatizer.lemmatize(w) for w in word_list])

        return lemmatized_output

    @calculate_time
    @handle_error
    def step_1(self):
        """
        lob: Property
        script: 1 Combine Hours and Counts Data.sas
        """
        self.sas_client.saslib("propcurr", path=self.propcurr)

        # fetch code from the SAS Script
        with open(
            os.path.join(self.sas_scripts_path, "1 Combine Hours and Counts Data.sas")
        ) as file:
            code = file.read()
        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS1.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in ["adjusters_decode2.sas7bdat", "hcoutput.sas7bdat"]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 1 executed successfully")
            self.logger.log(
                "Output file generated: adjusters_decode2.sas7bdat and hcoutput.sas7bdat",
                color=Fore.YELLOW,
            )

    @calculate_time
    @handle_error
    def step_2(self):
        """
        lob: Property
        script: 2 Data Prep.sas
        """
        # creating library, that is to be used internally in the SAS script to be executed
        params = {
            "propcurr": self.propcurr,
            "src": self.src,
            "home": self.home,
        }
        # passing the values of the different variables that are to be used internally inside the script
        for prm_name, prm_val in params.items():
            self.sas_client.saslib(prm_name, path=prm_val)

        self.sas_client.saslib("addrs", engine="XLSX", path=self.addrs)
        # fetch code from the SAS Script
        with open(os.path.join(self.sas_scripts_path, "2 Data Prep.sas")) as file:
            code = file.read()

        temp_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # modifying date format as per the requirement of program
        to_dt = temp_date.strftime("%d%B%Y").upper()
        from_dt = temp_date - timedelta(days=365)
        if from_dt.month == temp_date.month:
            from_dt = from_dt + timedelta(days=31)

        from_dt = from_dt.replace(day=1)
        from_dt = from_dt.strftime("%d%B%Y").upper()

        self.from_dt = f"'{from_dt}'"
        self.to_dt = f"'{to_dt}'"

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
            "from_dt": self.from_dt,
            "to_dt": self.to_dt,
        }
        # passing the values of the different variables that are to be used internally inside the script
        self.logger.log(f"Input parameters to the script: {params}")
        for prm_name, prm_val in params.items():
            self.sas_client.symput(prm_name, prm_val)
        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(
            code
        )  # , macrovars = {'year': year, 'last_folder': last_folder, 'from_dt': cutoff_modified, 'to_dt': end_modified}
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS2.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in ["CB_text.csv", "cb_text.sas7bdat"]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 2 executed successfully")
            self.logger.log(
                "Output file generated: CB_text.csv and cb_text.sas7bdat",
                color=Fore.YELLOW,
            )

    @calculate_time
    @handle_error
    def step_3(self):
        """
        lob: Property
        script: 3 Text Mining and Scoring.exe
        """

        # Preprocessing

        data_path = os.path.join(self.lob_output_dir, "CB_text.csv")

        self.logger.log("Fetching Data - CB_text.csv")
        df1 = pd.read_csv(data_path, index_col="SVC_REQ_NR", lineterminator="\n")
        self.logger.log("CB_text read successful")

        # Build text safely: source columns can contain NaN or non-string values.
        text_columns = ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc"]
        df1["TEXT1"] = (
            df1[text_columns]
            .fillna("")
            .astype(str)
            .agg(" ".join, axis=1)
        )

        # Use an explicit copy to avoid chained-assignment/view ambiguity.
        df2 = df1[["TEXT1"]].copy()
        pd.set_option("display.max_colwidth", 5000)
        df2["TEXT1"] = df2["TEXT1"].astype(str)
        df2["TEXT1"] = df2["TEXT1"].str.lower()
        df2.reset_index(inplace=True)

        df2["TEXT1"] = df2["TEXT1"].apply(
            lambda txt: self.remove_string_special_characters(txt)
        )

        # spaCy lemmatization
        total = len(df2)
        progress = 0

        try:
            spac_lemm = spacy.load("en_core_web_sm", disable=["parser", "ner"])
        except:
            en_core_web_sm.load()
            spac_lemm = spacy.load("en_core_web_sm", disable=["parser", "ner"])
        spac_lem_docs = []
        self.logger.log("Please wait for few mins...")
        for doc in df2["TEXT1"]:

            try:
                temp = spac_lemm(doc)
                spac_lem_docs.append(" ".join([token.lemma_ for token in temp]))
            except:
                spac_lem_docs.append(" ")

            progress += 1

        df2["SPAC"] = spac_lem_docs

        keywords = []
        keyphrases = None
        # the given file must have each keyword on a separate line, all lowercase
        with open(os.path.join(self.sas_scripts_path, "Keywords_lem.txt")) as file:
            keywords = file.read()

        keywords = ast.literal_eval(keywords)

        keyword_regex = {key: "" for key in keywords.keys()}
        for key in keyword_regex.keys():
            keyword_regex[key] = "|".join(keywords[key])

        # detects for presence of keywords
        for key in keyword_regex.keys():
            keyword_regex[key] = re.compile(keyword_regex[key])

        # create structure for storing keyword detections
        detections = {key: [] for key in keyword_regex.keys()}
        # for each document, check all of the regex
        for doc in df2["SPAC"]:
            for key, regex in keyword_regex.items():
                if re.findall(
                    regex, doc
                ):  # append 1 if regex finds a match, else append 0
                    detections[key].append(1)
                else:
                    detections[key].append(0)

        detections = pd.DataFrame(detections)
        detections["SVC_REQ_NR"] = df2["SVC_REQ_NR"]

        def prepare_pa_regex(filename):  # this creates the regex for pa
            file = open(filename, "r")
            regex = file.readlines()
            file.close()  # Remove new line characters from expression
            for i in range(len(regex)):
                regex[i] = regex[i].strip()

            ret = "".join(regex)  # join the parts together
            ret = ret[
                1:-1
            ]  # remove first and last characters, left over artifact from SAS processing
            ret = ret.replace("|home", "")
            ret = ret.replace("|pa", "")
            ret = (
                r"// ave | st | dr | rd |erie pa|address|pennsylvania|pittsburgh|philadelphia|pa st police|state pa|pa state police|pa driver license|"
                + ret
                + r"/g"
            )
            return re.compile(ret)

        # for every document, for each occurence of "pa",
        # run through more regex to determine if Pennsylvania or public adjuster

        matches = []

        for doc, i in zip(df2["SPAC"], range(len(df2))):
            if (
                detections["public_adjuster"].loc[i] == 1
            ):  # only check documents with "pa" or "public adjuster"
                match_list = re.findall(
                    "((\w+\W+){0,10}pa (\w+\W+){0,10})", df2["SPAC"].loc[i]
                )  # get 10 words around "pa"

                for element in match_list:
                    matches.append((i, element[0]))

        pa_regex = prepare_pa_regex(os.path.join(self.sas_scripts_path, "pa_regex.txt"))
        public_ad_regex = re.compile(
            "public adjuster|pa sent|pa present|the pa (?! state)|call pa |email pa |speak to pa |advise pa |with pa |from pa "
        )

        # for each occurence, check against Pennsylvania and public adjuster regex to determine which it is
        # if unable to determine, assume it means public adjuster
        for match in matches:
            i = match[0]
            doc = match[1]
            if re.findall(pa_regex, doc):
                detections["public_adjuster"].loc[i] = 0
            elif re.findall(public_ad_regex, doc):
                detections["public_adjuster"].loc[i] = 1
                continue

        scoringdata = df1.merge(detections, on=["SVC_REQ_NR", "SVC_REQ_NR"])
        scoringdata.drop(
            ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc", "TEXT1"],
            axis=1,
            inplace=True,
        )
        scoringdata.set_index("SVC_REQ_NR", inplace=True)

        self.logger.log("Fetching Model")

        modelh = cb.CatBoostRegressor()
        modelh.load_model(
            os.path.join(os.path.split(self.sas_scripts_path)[0], "Source", "HOv30")
        )

        # MISSING NUMERICS WILL BE ASSIGEND -1
        scoringdata.fillna(-1, inplace=True)

        try:
            if (scoringdata["SPEC_CRC"] == -1).all():
                scoringdata["SPEC_CRC"] = scoringdata["SPEC_CRC"].astype(
                    np.int_
                )  ## change here to fix Property
        except:
            pass

        # FLAG CATEGORICAL COLUMNS - NECESSARY TO UNLEACH CATBOOST POWER!
        categorical_features_indices = np.where(scoringdata.dtypes != np.float64)[0]

        # make it a test pool, run through model
        scrpl = cb.Pool(scoringdata, cat_features=categorical_features_indices)

        # DEPENDENT VARIABLE
        yCol = ["service_days"]
        # X VARIABLES - start with those that survived boruta
        xCol = [
            "chg_dc_EstimateCompleted",
            "chg_dc_SupplementApproved",
            "service_ContractorConnectionMana",
            "prior_period_cat",
            "losscaus_Hail",
            "expsr_LivingExpenses",
            "CLNG_DMG_IN",
            "EXTR_WALL_DMG_IN",
            "RF_DMG_IN",
            "AmountOfInsurance",
            "pub_adj",
            "ConstructionYear",
            "drivetime",
            "ADJPOSITIONTITLE",
            "cat",
            "losscaus_FireSmoke",
            "losscaus_WaterMold",
            "zip_density",
            "expsr_Content",
            "flag_Fatalities",
            "losscaus_TheftMissingLost",
            "chg_dc_ServiceRequestInProgress",
            "chg_dc_ServiceRequestWorkComplet",
            "chg_dc_ServiceRequestCanceled",
            "chg_dc_AssignmentReopened",
            "service_EnservioContentsValuatio",
            "service_TempHousing",
            "service_LadderAssist",
            "service_HSB",
            "service_PeerReview",
            "losscaus_VandalismRiotCivilCommt",
            "losscaus_FrozenPipes",
            "losscaus_MechanicalElectrclBrkdw",
            "losscaus_FoodSpoilage",
            "expsr_VehicleDamage",
            "expsr_GeneralDamage",
            "expsr_VesselDamage",
            "expsr_OtherStructure",
            "flag_ISS",
            "flag_CoverageinQuestion",
            "losscaus_TreeDebrisOnly",
            "chg_dc_AssignmentCompleted",
            "Construction",
            "cat_severity_ind",
            "losscaus_Wind",
            "ADJUSTERREPORTINGBRANCH",
            "accountant",
            "forensic",
            "structural_engineer",
            "mechanical_engineer",
            "litigation",
            "appraisal",
            "umpire",
            "examiner",
            "pollution",
            "public_adjuster",
            "cause_and_origin",
            "peer_review",
            "fast_team",
            "foreclosure",
            "employee_dishonesty",
            "identity_theft",
            "cyberscout",
            "intentional_act",
            "pricing_dispute",
            "damage_dispute",
            "reservation_rights",
        ]

        # CREATE X & Y DATA
        x = scoringdata[xCol]
        y = scoringdata[yCol]

        # score model - prob turns 0/1 (predict) to relative probability of 0 and 1
        pred = modelh.predict(scrpl)

        scoringdata["phat"] = pred[:]
        dfs2 = scoringdata[["phat"]]

        # MAKE SURE ALL Xs ARE PREPARED EXACTLY THE SAME WAY AS WHEN THE DATA WAS MODELED
        # THE RECORDS FROM THE ORIGINAL DATASET (df) AND "x series" MUST PRESERVE ORDER INTEGRITY (nth RECORD IN df & x must be the same)
        # CREATE A COPY OF ORIGINAL DATASET
        # MUST CONTAIN ALL RECORDS IN THE SAME ORDER AS THE "x series"
        scored = scoringdata.copy()

        # MAKE A PREDICTION ON ENTIRE Xs
        predAll = modelh.predict(x)

        # APPEND SCORE TO DATASET
        scored["pred"] = predAll[:]

        # make index a column so that can keep in merge below
        scored["drpno"] = scored.index
        scored = scored[["drpno", "pred"]]

        # CREATE A SHAP TREE EXPLAINER FOR THE MODEL
        explainer = shap.TreeExplainer(modelh)
        # CREATE SHAP VALUES FOR ALL Xs
        sValues = explainer.shap_values(x)

        # OVERALL MEAN PREDICTIONS - ALL SHAP VALUES DEVIATE FROM THIS
        meanPred = explainer.expected_value

        # CONVERT SHAP VALUES TO DATAFRAME
        shapDf = pd.DataFrame(sValues, columns=[x.columns.tolist()])

        # ADD ON MEAN PREDICTION
        shapDf["baseline_mean"] = meanPred

        # IGNORE INDEX (NEED TO MAINTAIN ROW SORTING INTEGRITY HERE)
        scored.reset_index(drop=True, inplace=True)
        shapDf.reset_index(drop=True, inplace=True)
        # MERGE ON SHAP VALUES
        scoredShap = pd.concat([scored, shapDf], axis=1, sort=False)

        # EXPORT
        self.logger.log("Exporting Output: model_shap.csv")
        output_file_path = os.path.join(self.lob_output_dir, "model_shap.csv")
        scoredShap.to_csv(output_file_path, index=True)

        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("Python Model executed successfully")
            self.logger.log("Output file generated: model_shap.csv", color=Fore.YELLOW)

    @calculate_time
    @handle_error
    def step_4(self):
        """
        lob: Property
        script: 4 Data Prep - CP.sas
        """
        # creating library, th at is to be used internally in the SAS script to be executed
        params = {
            "propcurr": self.propcurr,
            "src": self.src,
            "home": self.home,
            "ESB": self.ESB,
            "FSG": self.FSG,
            "UFX": self.UFX,
            "UPP": self.UPP,
        }
        # passing the values of the different variables that are to be used internally inside the script
        for prm_name, prm_val in params.items():
            self.sas_client.saslib(prm_name, path=prm_val)
        self.sas_client.saslib("addrs", engine="XLSX", path=self.addrs)

        # fetch code from the SAS Script
        with open(os.path.join(self.sas_scripts_path, "4 Data Prep - CP.sas")) as file:
            code = file.read()

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")
        # passing the values of variables, to be used inside the SAS script
        params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
            "from_dt": self.from_dt,
            "to_dt": self.to_dt,
        }
        # passing the values of the different variables that are to be used internally inside the script
        self.logger.log(f"Input parameters to the script: {params}")
        for prm_name, prm_val in params.items():
            self.sas_client.symput(prm_name, prm_val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS4.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        output_file_path = os.path.join(self.lob_output_dir, "CB_text_CP.csv")
        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("SAS script 4 executed successfully")
            self.logger.log("Output file generated: CB_text_CP.csv", color=Fore.YELLOW)

    @calculate_time
    @handle_error
    def step_5(self):
        """
        lob: Property
        script: 5 Text Mining and Scoring - CP.exe
        """
        data_path = os.path.join(self.lob_output_dir, "CB_text_CP.csv")
        self.logger.log("Fetching Data - CB_text_CP.csv")
        df1 = pd.read_csv(data_path, index_col="SVC_REQ_NR", lineterminator="\n")
        self.logger.log("Read CB_text_CP Successfully")

        # Stack all the fields together, then apply different cleaning processes
        # Build text safely: source columns can contain NaN or non-string values.
        text_columns = ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc"]
        df1["TEXT1"] = (
            df1[text_columns]
            .fillna("")
            .astype(str)
            .agg(" ".join, axis=1)
        )

        # Use an explicit copy to avoid chained-assignment/view ambiguity.
        df2 = df1[["TEXT1"]].copy()
        pd.set_option("display.max_colwidth", 5000)
        df2["TEXT1"] = df2["TEXT1"].astype(str)
        df2["TEXT1"] = df2["TEXT1"].str.lower()
        df2.reset_index(inplace=True)

        # df2['TEXT1'] = df2['TEXT1'].apply(lambda txt: removeStopWords(txt))
        df2["TEXT1"] = df2["TEXT1"].apply(
            lambda txt: self.remove_string_special_characters(txt)
        )

        # spaCy lemmatization
        total = len(df2)
        progress = 0

        spac_lemm = spacy.load("en_core_web_sm", disable=["parser", "ner"])
        spac_lem_docs = []
        self.logger.log("Please wait for few mins...")
        for doc in df2["TEXT1"]:

            try:
                temp = spac_lemm(doc)
                spac_lem_docs.append(" ".join([token.lemma_ for token in temp]))
            except:
                spac_lem_docs.append(" ")

            progress += 1

        df2["SPAC"] = spac_lem_docs

        keywords = []
        keyphrases = None
        # the given file must have each keyword on a separate line, all lowercase
        with open(
            os.path.join(self.sas_scripts_path, "Keywords_lem.txt")
        ) as file:  # replace the filepath above and filename in quotes on this line with the correct one
            keywords = file.read()

        keywords = ast.literal_eval(keywords)  # now keywords are in dictionary format

        keyword_regex = {key: "" for key in keywords.keys()}
        for key in keyword_regex.keys():
            keyword_regex[key] = "|".join(keywords[key])

        # detects for presence of keywords
        for key in keyword_regex.keys():
            keyword_regex[key] = re.compile(keyword_regex[key])

        # create structure for storing keyword detections
        detections = {key: [] for key in keyword_regex.keys()}
        # for each document, check all of the regex
        for doc in df2["SPAC"]:
            for key, regex in keyword_regex.items():
                if re.findall(
                    regex, doc
                ):  # append 1 if regex finds a match, else append 0
                    detections[key].append(1)
                else:
                    detections[key].append(0)

        detections = pd.DataFrame(detections)
        detections["SVC_REQ_NR"] = df2["SVC_REQ_NR"]

        def prepare_pa_regex(filename):  # this creates the regex for pa
            file = open(filename, "r")
            regex = file.readlines()
            file.close()  # Remove new line characters from expression
            for i in range(len(regex)):
                regex[i] = regex[i].strip()

            ret = "".join(regex)  # join the parts together
            ret = ret[
                1:-1
            ]  # remove first and last characters, left over artifact from SAS processing
            ret = ret.replace("|home", "")
            ret = ret.replace("|pa", "")
            ret = (
                r"// ave | st | dr | rd |erie pa|address|pennsylvania|pittsburgh|philadelphia|pa st police|state pa|pa state police|pa driver license|"
                + ret
                + r"/g"
            )
            return re.compile(ret)

        # for every document, for each occurence of "pa",
        # run through more regex to determine if Pennsylvania or public adjuster

        matches = []

        for doc, i in zip(df2["SPAC"], range(len(df2))):
            if (
                detections["public_adjuster"].loc[i] == 1
            ):  # only check documents with "pa" or "public adjuster"
                match_list = re.findall(
                    "((\w+\W+){0,10}pa (\w+\W+){0,10})", df2["SPAC"].loc[i]
                )  # get 10 words around "pa"

                for element in match_list:
                    matches.append((i, element[0]))

        pa_regex = prepare_pa_regex(os.path.join(self.sas_scripts_path, "pa_regex.txt"))
        public_ad_regex = re.compile(
            "public adjuster|pa sent|pa present|the pa (?! state)|call pa |email pa |speak to pa |advise pa |with pa |from pa "
        )

        # for each occurence, check against Pennsylvania and public adjuster regex to determine which it is
        # if unable to determine, assume it means public adjuster
        for match in matches:
            i = match[0]
            doc = match[1]
            if re.findall(pa_regex, doc):
                detections["public_adjuster"].loc[i] = 0
            elif re.findall(public_ad_regex, doc):
                detections["public_adjuster"].loc[i] = 1
                continue

        scoringdata = df1.merge(detections, on=["SVC_REQ_NR", "SVC_REQ_NR"])
        scoringdata.drop(
            ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc", "TEXT1"],
            axis=1,
            inplace=True,
        )
        scoringdata.set_index("SVC_REQ_NR", inplace=True)

        # import current model

        modelh = cb.CatBoostRegressor()
        modelh.load_model(
            os.path.join(os.path.split(self.sas_scripts_path)[0], "Source", "CPv14")
        )

        # MISSING NUMERICS WILL BE ASSIGEND -1
        scoringdata.fillna(-1, inplace=True)

        # check only if -1 is present then convert to int
        try:
            if (scoringdata["SPEC_CRC"] == -1).all():
                scoringdata["SPEC_CRC"] = scoringdata["SPEC_CRC"].astype(
                    np.int_
                )  ## change here to fix Property
        except:
            pass

        scoringdata["service_HVACi"].fillna(0, inplace=True)
        scoringdata["service_HVACi"] = scoringdata["service_HVACi"].astype("int")
        # print(scoringdata["service_HVACi"].dtype)
        # FLAG CATEGORICAL COLUMNS - NECESSARY TO UNLEACH CATBOOST POWER!
        categorical_features_indices = np.where(scoringdata.dtypes != np.float64)[0]

        # make it a test pool, run through model
        scrpl = cb.Pool(scoringdata, cat_features=categorical_features_indices)

        # DEPENDENT VARIABLE
        yCol = ["service_days"]
        # X VARIABLES - start with those that survived boruta
        xCol = [
            "chg_dc_EstimateCompleted",
            "chg_dc_ServiceRequestInProgress",
            "losscaus_Hail",
            "losscaus_FireSmoke",
            "expsr_GeneralDamage",
            "expsr_LivingExpenses",
            "incidtyp_Incident",
            "flag_ISS",
            "buildingage",
            "exposure",
            "drivetime",
            "ADJUSTERREPORTINGBRANCH",
            "ADJPOSITIONTITLE",
            "pub_adj",
            "limit",
            "onevoicegroup",
            "losscaus_WaterMold",
            "losscaus_DataBreach",
            "cat",
            "MiddleMarket",
            "RF_DMG_IN",
            "service_LadderAssist",
            "chg_dc_SupplementApproved",
            "EXTR_WALL_DMG_IN",
            "chg_dc_AssignmentReopened",
            "service_ContractorConnectionMana",
            "service_IADaily",
            "service_HSB",
            "service_HVACi",
            "losscaus_FrozenPipes",
            "POL_TYP_DC",
            "losscaus_Wind",
            "cat_severity_ind",
            "SPEC_CRC",
            "accountant",
            "forensic",
            "structural_engineer",
            "mechanical_engineer",
            "litigation",
            "appraisal",
            "umpire",
            "examiner",
            "pollution",
            "public_adjuster",
            "cause_and_origin",
            "peer_review",
            "fast_team",
            "foreclosure",
            "employee_dishonesty",
            "identity_theft",
            "cyberscout",
            "intentional_act",
            "pricing_dispute",
            "damage_dispute",
            "reservation_rights",
        ]

        # CREATE X & Y DATA
        x = scoringdata[xCol]
        y = scoringdata[yCol]

        # score model - prob turns 0/1 (predict) to relative probability of 0 and 1
        pred = modelh.predict(scrpl)

        # append second column (likelihood of score) to dataset
        scoringdata["phat"] = pred[:]
        dfs2 = scoringdata[["phat"]]

        # MAKE SURE ALL Xs ARE PREPARED EXACTLY THE SAME WAY AS WHEN THE DATA WAS MODELED
        # THE RECORDS FROM THE ORIGINAL DATASET (df) AND "x series" MUST PRESERVE ORDER INTEGRITY (nth RECORD IN df & x must be the same)
        # CREATE A COPY OF ORIGINAL DATASET
        # MUST CONTAIN ALL RECORDS IN THE SAME ORDER AS THE "x series"
        scored = scoringdata.copy()

        # MAKE A PREDICTION ON ENTIRE Xs
        predAll = modelh.predict(x)

        # APPEND SCORE TO DATASET
        scored["pred"] = predAll[:]

        # make index a column so that can keep in merge below
        scored["drpno"] = scored.index
        scored = scored[["drpno", "pred"]]

        # CREATE A SHAP TREE EXPLAINER FOR THE MODEL
        explainer = shap.TreeExplainer(modelh)
        # CREATE SHAP VALUES FOR ALL Xs
        sValues = explainer.shap_values(x)

        # OVERALL MEAN PREDICTIONS - ALL SHAP VALUES DEVIATE FROM THIS
        meanPred = explainer.expected_value

        # CONVERT SHAP VALUES TO DATAFRAME
        shapDf = pd.DataFrame(sValues, columns=[x.columns.tolist()])

        # ADD ON MEAN PREDICTION
        shapDf["baseline_mean"] = meanPred

        # IGNORE INDEX (NEED TO MAINTAIN ROW SORTING INTEGRITY HERE)
        scored.reset_index(drop=True, inplace=True)
        shapDf.reset_index(drop=True, inplace=True)
        # MERGE ON SHAP VALUES
        scoredShap = pd.concat([scored, shapDf], axis=1, sort=False)

        # EXPORT
        self.logger.log("Exporting Output: model_shap_cp.csv")
        output_file_path = os.path.join(self.lob_output_dir, "model_shap_cp.csv")
        scoredShap.to_csv(output_file_path, index=True)

        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("Python Model executed successfully")
            self.logger.log(
                "Output file generated: model_shap_cp.csv", color=Fore.YELLOW
            )

    @calculate_time
    @handle_error
    def step_6(self):
        """
        lob: Property
        script: 6 Import and Prep Python Output v2 Superfile Fixes.sas
        """

        # creating library, that is to be used internally in the SAS script to be executed
        self.sas_client.saslib("propcurr", path=self.propcurr)

        self.sas_client.saslib("src", path=self.src)

        # fetch code from the SAS Script
        with open(
            os.path.join(
                self.sas_scripts_path,
                "6 Import and Prep Python Output v2 Superfile Fixes.sas",
            )
        ) as file:
            code = file.read()

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # passing the values of the different variables that are to be used internally inside the script
        sas_params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
        }
        self.logger.log(f"Input parameters to the script: {sas_params}")
        for param, val in sas_params.items():
            self.sas_client.symput(param, val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.join(self.lob_output_dir, "Log_SAS6.txt")
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in [
                "QlikSuperfile_output.xls",
                "QlikAdjustments SAS_output.xlsx",
                "regn_adjs.sas7bdat",
            ]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 6 executed successfully")
            self.logger.log(
                "Output: regn_adjs.sas7bdat, QlikAdjustments SAS_output.xlsx and QlikSuperfile_output.xls",
                color=Fore.YELLOW,
            )


class PropertyV2(BaseLOB):

    def round_to_multiple(self, number, multiple):
        return multiple * round(number / multiple)

    def get_lob_name(self) -> str:
        return "Property V2"

    def get_script_names(self) -> List[str]:
        return [
            "1 Combine Hours and Counts Data.sas",
            "2 Data Prep - PP.sas",
            "3 Data Prep - CP.sas",
            "4 Dwelling Total Loss - Recursive.sas",
            "6 Import and Prep Python Output v2 Superfile Fixes.sas",
            "Keywords_lem.txt",
            "pa_regex.txt",
        ]

    def get_output_file_names(self) -> List[str]:
        return [
            "QlikAdjustments SAS_output.xlsx",
            "QlikSuperfile_output.xlsx",
        ]

    def initialize_variables_for_sas(self):
        if self.path_type == "local":
            self.propcurr = self.lib_path
            self.src = self.lib_path
        else:
            self.propcurr = convert_path_to_lib(self.lib_path)

            self.src = convert_path_to_lib(
                os.path.join(os.path.split(self.sas_scripts_path)[0], "Source")
            )
        self.home = "/ere/warehouse/homeowners"
        self.addrs = "/ere/local/shared/actuarial/Share/Claims/WPC/hrisaddr.xlsx"
        self.USERS = "/ere/local/shared/claims/Claims Analytics/Datasets/ECC_Users"
        self.ESB = "/ere/warehouse/eriesecurebusiness"
        self.FSG = "/ere/warehouse/fivestar"
        self.UFX = "/ere/warehouse/ultraflex"
        self.UPP = "/ere/warehouse/ultrapackplus"

    def remove_string_special_characters(self, s):
        """
        Remove special characters and normalize text.
        Missing values are returned as empty strings so re.sub()
        never receives NaN or another non-string value.
        """
        if pd.isna(s):
            return ""

        if not isinstance(s, str):
            s = str(s)

        # Keep only letters and whitespace.
        stripped = re.sub(r"[^a-zA-Z\s]", " ", s)

        # Normalize whitespace and remove leading/trailing spaces.
        stripped = re.sub(r"\s+", " ", stripped).strip()

        return stripped.lower()

    def removeStopWords(self, txtIn):
        customList = []
        # Stopword removal
        stopWords = stopwords.words("english") + customList

        NSW = []
        for word in nltk.word_tokenize(txtIn):
            if word not in stopWords:
                # APPEND ON NON-STOP WORDS
                NSW.append(word)

        # JOIN WORDS IN LIST
        txtOut = " ".join(NSW)

        return txtOut

    """
    def combineAbbreviations(abbreviation_list, replacement, text):

        #This function will take a string of text, find all abbreviations of a word, and combine them into
        #the replacement word that is passed in. Ex. atty, aty will be combined to "attorney"

            #Input: list, string, string
            #Output: string (with replaced words)


        for word in abbreviation_list:
            text = re.sub(rf"\b{word}\b", replacement, text)

        return text
    """

    def nltk_lemmatizer(self, text):
        """
        This function will take a string (sentence) and lemmatize it

            Input: string
            Output: string
        """

        # Tokenize: Split the sentence into words
        word_list = nltk.word_tokenize(text)

        # Lemmatize list of words and join
        lemmatized_output = " ".join([lemmatizer.lemmatize(w) for w in word_list])

        return lemmatized_output

    @calculate_time
    @handle_error
    def step_1(self):
        """
        lob: Property
        script: 1 Combine Hours and Counts Data.sas
        """
        self.sas_client.saslib("propcurr", path=self.propcurr)

        # fetch code from the SAS Script
        with open(
            os.path.join(self.sas_scripts_path, "1 Combine Hours and Counts Data.sas")
        ) as file:
            code = file.read()

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS1.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in ["adjusters_decode2.sas7bdat", "hcoutput.sas7bdat"]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 1 executed successfully")
            self.logger.log(
                "Output file generated: adjusters_decode2.sas7bdat and hcoutput.sas7bdat",
                color=Fore.YELLOW,
            )

    @calculate_time
    @handle_error
    def step_2(self):
        """
        lob: Property
        script: 2 Data Prep - PP.sas
        """
        # creating library, that is to be used internally in the SAS script to be executed
        params = {
            "propcurr": self.propcurr,
            "src": self.src,
            "home": self.home,
        }
        # passing the values of the different variables that are to be used internally inside the script
        for prm_name, prm_val in params.items():
            self.sas_client.saslib(prm_name, path=prm_val)

        self.sas_client.saslib("addrs", engine="XLSX", path=self.addrs)

        # fetch code from the SAS Script
        with open(os.path.join(self.sas_scripts_path, "2 Data Prep - PP.sas")) as file:
            code = file.read()

        temp_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # modifying date format as per the requirement of program
        to_dt = temp_date.strftime("%d%B%Y").upper()
        from_dt = temp_date - timedelta(days=365)
        if from_dt.month == temp_date.month:
            from_dt = from_dt + timedelta(days=31)

        from_dt = from_dt.replace(day=1)
        from_dt = from_dt.strftime("%d%B%Y").upper()

        self.from_dt = f"'{from_dt}'"
        self.to_dt = f"'{to_dt}'"

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
            "from_dt": self.from_dt,
            "to_dt": self.to_dt,
        }
        # passing the values of the different variables that are to be used internally inside the script
        self.logger.log(f"Input parameters to the script: {params}")
        for prm_name, prm_val in params.items():
            self.sas_client.symput(prm_name, prm_val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(
            code
        )  # , macrovars = {'year': year, 'last_folder': last_folder, 'from_dt': cutoff_modified, 'to_dt': end_modified}
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS2.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in ["CB_text_PP.csv", "pp_cb_text7.sas7bdat"]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 2 executed successfully")
            self.logger.log(
                "Output file generated: CB_text_PP.csv and pp_cb_text7.sas7bdat",
                color=Fore.YELLOW,
            )

    @calculate_time
    @handle_error
    def step_3(self):
        """
        lob: Property
        script: 3 Data Prep - CP.sas
        """
        # creating library, th at is to be used internally in the SAS script to be executed
        params = {
            "propcurr": self.propcurr,
            "src": self.src,
            "home": self.home,
            "ESB": self.ESB,
            "FSG": self.FSG,
            "UFX": self.UFX,
            "UPP": self.UPP,
        }
        # passing the values of the different variables that are to be used internally inside the script
        for prm_name, prm_val in params.items():
            self.sas_client.saslib(prm_name, path=prm_val)
        self.sas_client.saslib("addrs", engine="XLSX", path=self.addrs)

        # fetch code from the SAS Script
        with open(os.path.join(self.sas_scripts_path, "3 Data Prep - CP.sas")) as file:
            code = file.read()

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # passing the values of variables, to be used inside the SAS script
        params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
            "from_dt": self.from_dt,
            "to_dt": self.to_dt,
        }
        # passing the values of the different variables that are to be used internally inside the script
        self.logger.log(f"Input parameters to the script: {params}")
        for prm_name, prm_val in params.items():
            self.sas_client.symput(prm_name, prm_val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS3.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        output_file_path = os.path.join(self.lob_output_dir, "CB_text_CP.csv")

        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("SAS script 3 executed successfully")
            self.logger.log("Output file generated: CB_text_CP.csv", color=Fore.YELLOW)

    @calculate_time
    @handle_error
    def step_4(self):
        """
        lob: Property
        script: 4 Dwelling Total Loss - Recursive.sas
        """
        # creating library, that is to be used internally in the SAS script to be executed
        params = {
            "propcurr": self.propcurr,
            "src": self.src,
            "home": self.home,
            "USERS": self.USERS,
            "ESB": self.ESB,
            "FSG": self.FSG,
            "UFX": self.UFX,
            "UPP": self.UPP,
        }
        # passing the values of the different variables that are to be used internally inside the script
        for prm_name, prm_val in params.items():
            self.sas_client.saslib(prm_name, path=prm_val)
        self.sas_client.saslib("addrs", engine="XLSX", path=self.addrs)

        # fetch code from the SAS Script
        with open(
            os.path.join(self.sas_scripts_path, "4 Dwelling Total Loss - Recursive.sas")
        ) as file:
            code = file.read()

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        temp_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # modifying date format as per the requirement of program
        custom_to_dt = temp_date.strftime("%d%b%Y").upper()

        # passing the values of variables, to be used inside the SAS script
        params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
            "from_dt": self.from_dt,
            "to_dt": f"'{custom_to_dt}'",
        }
        # passing the values of the different variables that are to be used internally inside the script
        self.logger.log(f"Input parameters to the script: {params}")
        for prm_name, prm_val in params.items():
            self.sas_client.symput(prm_name, prm_val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.abspath(os.path.join(self.lob_output_dir, "Log_SAS4.txt"))
        save_sas_log(sas_log, results_dict["LOG"])

        output_file_path = os.path.join(
            self.lob_output_dir, "Dwelling Total Loss Compliance.csv"
        )

        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("SAS script 4 executed successfully")
            self.logger.log(
                "Output file generated: Dwelling Total Loss Compliance.csv",
                color=Fore.YELLOW,
            )

    @calculate_time
    @handle_error
    def step_5(self):
        """
        lob: Property
        script: 5 Text Mining and Scoring.exe
        """

        # Preprocessing
        data_path_pp = os.path.join(self.lob_output_dir, "CB_text_PP.csv")

        self.logger.log("Fetching Data - CB_text_PP.csv")
        df_pp = pd.read_csv(data_path_pp, index_col="SVC_REQ_NR", lineterminator="\n")
        df_pp["LOB"] = "Personal"
        self.logger.log("CB_text_PP read successful")

        data_path_cp = os.path.join(self.lob_output_dir, "CB_text_CP.csv")

        self.logger.log("Fetching Data - CB_text_CP.csv")
        df_cp = pd.read_csv(data_path_cp, index_col="SVC_REQ_NR", lineterminator="\n")
        df_cp["LOB"] = "Commercial"
        self.logger.log("CB_text_CP read successful")

        df1 = pd.concat([df_pp, df_cp], axis=0)

        # Build text safely: source columns can contain NaN or non-string values.
        text_columns = ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc"]
        df1["TEXT1"] = (
            df1[text_columns]
            .fillna("")
            .astype(str)
            .agg(" ".join, axis=1)
        )

        # Use an explicit copy to avoid chained-assignment/view ambiguity.
        df2 = df1[["TEXT1"]].copy()
        pd.set_option("display.max_colwidth", 5000)
        df2["TEXT1"] = df2["TEXT1"].astype(str)
        df2["TEXT1"] = df2["TEXT1"].str.lower()
        df2.reset_index(inplace=True)

        df2["TEXT1"] = df2["TEXT1"].apply(
            lambda txt: self.remove_string_special_characters(txt)
        )

        # spaCy lemmatization
        total = len(df2)
        progress = 0

        try:
            spac_lemm = spacy.load("en_core_web_sm", disable=["parser", "ner"])
        except:
            en_core_web_sm.load()
            spac_lemm = spacy.load("en_core_web_sm", disable=["parser", "ner"])
        spac_lem_docs = []
        self.logger.log("Please wait for few mins...")
        for doc in df2["TEXT1"]:

            try:
                temp = spac_lemm(doc)
                spac_lem_docs.append(" ".join([token.lemma_ for token in temp]))
            except:
                spac_lem_docs.append(" ")

            progress += 1

        df2["SPAC"] = spac_lem_docs

        keywords = []
        keyphrases = None
        # the given file must have each keyword on a separate line, all lowercase
        with open(os.path.join(self.sas_scripts_path, "Keywords_lem.txt")) as file:
            keywords = file.read()

        keywords = ast.literal_eval(keywords)

        keyword_regex = {key: "" for key in keywords.keys()}
        for key in keyword_regex.keys():
            keyword_regex[key] = "|".join(keywords[key])

        # detects for presence of keywords
        for key in keyword_regex.keys():
            keyword_regex[key] = re.compile(keyword_regex[key])

        # create structure for storing keyword detections
        detections = {key: [] for key in keyword_regex.keys()}

        # for each document, check all of the regex
        for doc in df2["SPAC"]:
            for key, regex in keyword_regex.items():
                if re.findall(
                    regex, doc
                ):  # append 1 if regex finds a match, else append 0
                    detections[key].append(1)
                else:
                    detections[key].append(0)

        detections = pd.DataFrame(detections)
        detections["SVC_REQ_NR"] = df2["SVC_REQ_NR"]

        def prepare_pa_regex(filename):  # this creates the regex for pa
            file = open(filename, "r")
            regex = file.readlines()
            file.close()  # Remove new line characters from expression
            for i in range(len(regex)):
                regex[i] = regex[i].strip()

            ret = "".join(regex)  # join the parts together
            ret = ret[
                1:-1
            ]  # remove first and last characters, left over artifact from SAS processing
            ret = ret.replace("|home", "")
            ret = ret.replace("|pa", "")
            ret = (
                r"// ave | st | dr | rd |erie pa|address|pennsylvania|pittsburgh|philadelphia|pa st police|state pa|pa state police|pa driver license|"
                + ret
                + r"/g"
            )
            return re.compile(ret)

        # for every document, for each occurence of "pa",
        # run through more regex to determine if Pennsylvania or public adjuster

        matches = []

        for doc, i in zip(df2["SPAC"], range(len(df2))):
            if (
                detections["public_adjuster"].loc[i] == 1
            ):  # only check documents with "pa" or "public adjuster"
                match_list = re.findall(
                    "((\w+\W+){0,10}pa (\w+\W+){0,10})", df2["SPAC"].loc[i]
                )  # get 10 words around "pa"

                for element in match_list:
                    matches.append((i, element[0]))

        pa_regex = prepare_pa_regex(os.path.join(self.sas_scripts_path, "pa_regex.txt"))
        public_ad_regex = re.compile(
            "public adjuster|pa sent|pa present|the pa (?! state)|call pa |email pa |speak to pa |advise pa |with pa |from pa "
        )

        # for each occurence, check against Pennsylvania and public adjuster regex to determine which it is
        # if unable to determine, assume it means public adjuster
        for match in matches:
            i = match[0]
            doc = match[1]
            if re.findall(pa_regex, doc):
                detections["public_adjuster"].loc[i] = 0
            elif re.findall(public_ad_regex, doc):
                detections["public_adjuster"].loc[i] = 1
                continue

        scoringdata = df1.merge(detections, on=["SVC_REQ_NR", "SVC_REQ_NR"])
        scoringdata.drop(
            ["CLAIMDESCRIPTION", "CLAIMSUMMARY", "incid_dc", "TEXT1"],
            axis=1,
            inplace=True,
        )
        # scoringdata.set_index("SVC_REQ_NR", inplace=True)

        # Add Dwelling Total Loss Data onto Dataset
        data_dwell = os.path.join(
            self.lob_output_dir, "Dwelling Total Loss Compliance.csv"
        )

        df_dwell = pd.read_csv(data_dwell)
        df_dwell["CLM_NTRL_ID"] = df_dwell["CLM_NTRL_ID"].astype(str)
        df_dwell = df_dwell.rename(
            columns={"Dwelling Total Loss Indicator": "DWLG_TOT_LOSS_IN"}
        )

        scoringdata["CLM_NTRL_ID"] = scoringdata["CLM_NTRL_ID"].astype(str)
        scoringdata = scoringdata.merge(
            df_dwell[["DWLG_TOT_LOSS_IN", "CLM_NTRL_ID"]],
            how="left",
            left_on="CLM_NTRL_ID",
            right_on="CLM_NTRL_ID",
        )

        scoringdata.set_index("SVC_REQ_NR", inplace=True)

        # Data Prep before Scoring
        scoringdata["DWLG_TOT_LOSS_IN"] = scoringdata["DWLG_TOT_LOSS_IN"].replace(
            {"Not Answered": 0, "N": 0, "Y": 1}
        )
        scoringdata["DWLG_TOT_LOSS_IN"] = scoringdata["DWLG_TOT_LOSS_IN"].fillna(0)
        scoringdata["DWLG_TOT_LOSS_IN"] = scoringdata["DWLG_TOT_LOSS_IN"].astype(str)

        scoringdata["InspectionPerformed"] = scoringdata["insp_pfrm_dt"].apply(
            lambda x: 0 if pd.isna(x) else 1
        )
        scoringdata["InspectionPerformed"] = scoringdata.apply(
            lambda row: (
                -1 if row["LOB"] == "Commercial" else row["InspectionPerformed"]
            ),
            axis=1,
        )

        # Zero out drivetime for certain job roles
        scoringdata["drivetime"] = scoringdata.apply(
            lambda row: (
                0
                if row["ADJPOSITIONTITLE"] == "Inside Property Adjuster"
                else row["drivetime"]
            ),
            axis=1,
        )
        scoringdata["drivetime"] = scoringdata.apply(
            lambda row: (
                0
                if row["ADJPOSITIONTITLE"] == "Catastrophe Property Adjuster"
                else row["drivetime"]
            ),
            axis=1,
        )

        # only count drivetime for records where inspection performed was indicated in Symbility
        scoringdata["drivetime"] = scoringdata.apply(
            lambda row: 0 if row["InspectionPerformed"] == 0 else row["drivetime"],
            axis=1,
        )

        scoringdata["drivetime"] = scoringdata["drivetime"].replace({-1: 0})
        scoringdata["drivetime"] = scoringdata["drivetime"].replace({-99: 0})

        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 40 if ((x > 0) & (x <= 40)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 120 if ((x > 60) & (x <= 120)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 180 if ((x > 120) & (x <= 180)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 240 if ((x > 180) & (x <= 240)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 300 if ((x > 240) & (x <= 300)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 360 if ((x > 300) & (x <= 360)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 420 if ((x > 360) & (x <= 420)) else x
        )
        scoringdata["drivetime"] = scoringdata["drivetime"].apply(
            lambda x: 480 if ((x > 420) & (x <= 480)) else x
        )

        scoringdata["SPEC_CRC"] = scoringdata["SPEC_CRC"].fillna("-1")
        scoringdata["SPEC_CRC"] = scoringdata["SPEC_CRC"].apply(
            lambda x: 0 if x == "-1" else 1
        )

        scoringdata["IncurredLoss"] = (
            scoringdata["TOT_PMT_RPTG_AM"] + scoringdata["AVLB_RPTG_RESV_AM"]
        )
        scoringdata["IncurredLoss"] = scoringdata["IncurredLoss"].apply(
            lambda x: int(x)
        )
        bins = [0, 2700, 6526, 12347, 22493, 999999999]
        labels = [1, 2, 3, 4, 5]
        data = scoringdata["IncurredLoss"].values
        result = pd.cut(data, bins=bins, labels=labels)
        scoringdata["IL_bucket"] = result.tolist()
        scoringdata["IL_bucket"] = scoringdata["IL_bucket"].astype(str)

        scoringdata["public_adjuster"] = scoringdata[
            ["pub_adj", "public_adjuster"]
        ].max(axis=1)

        scoringdata["buildingage"] = scoringdata.apply(
            lambda row: (
                datetime.now().year - row["ConstructionYear"]
                if pd.isna(row["buildingage"])
                else row["buildingage"]
            ),
            axis=1,
        )
        scoringdata["buildingage_rnd"] = scoringdata[["buildingage"]].apply(
            lambda x: self.round_to_multiple(x, 10)
        )
        CAP = 60
        scoringdata["buildingage_rnd"] = scoringdata["buildingage_rnd"].apply(
            lambda x: min(x, CAP)
        )
        scoringdata["buildingage_rnd"] = scoringdata["buildingage_rnd"].astype(float)

        VARNAME = "service_LadderAssist"
        CAP = 3
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "service_PeerReview"
        CAP = 1
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "service_ContractorConnectionMana"
        NEWNAME = "service_ContractConnectMan"
        CAP = 1
        scoringdata[f"{NEWNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        scoringdata["ADJUSTERREPORTINGBRANCH"] = scoringdata[
            "ADJUSTERREPORTINGBRANCH"
        ].apply(lambda x: "Allentown" if x == "Blank" else x)

        scoringdata["Construction"] = scoringdata["Construction"].replace(
            {
                "Brick": "Brick or Masonry",
                "Brick Veneer": "Brick Veneer or Masonry Veneer",
                "Modular": "Manufactured Home",
            }
        )

        VARNAME = "chg_dc_AssignmentReopened"
        CAP = 2
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_EstimateCompleted"
        CAP = 5
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_ServiceRequestInProgress"
        CAP = 6
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_ServiceRequestWorkComplet"
        CAP = 4
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_SupplementApproved"
        CAP = 4
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_AssignmentCompleted"
        CAP = 3
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "service_IADaily"
        CAP = 1
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "service_EnservioContentsValuatio"
        NEWNAME = "service_EnservioContentsVal"
        CAP = 4
        scoringdata[f"{NEWNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "chg_dc_ServiceRequestCanceled"
        CAP = 1
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        scoringdata["POL_TYP_DC"] = scoringdata["LOB"].apply(
            lambda x: "HP" if x == "Personal" else x
        )

        scoringdata["onevoicegroup"] = scoringdata["onevoicegroup"].replace({"#": -1})

        scoringdata["limit"] = scoringdata["limit"].replace({"other": "Other", "#": -1})

        scoringdata["AmountOfInsurance"] = scoringdata["AmountOfInsurance"].fillna(-1)

        scoringdata = scoringdata.fillna(-1)

        scoringdata["exposure"] = scoringdata["exposure"].apply(
            lambda x: 10000000 if ((x >= 6000000) & (x <= 10000000)) else x
        )
        scoringdata["exposure"] = scoringdata["exposure"].apply(
            lambda x: 4000000 if ((x >= 2000000) & (x <= 4000000)) else x
        )

        scoringdata["legal"] = scoringdata[["legal", "litigation"]].max(axis=1)

        # scoringdata['LetterCount'] = scoringdata['LetterCount'].str.strip('\r')
        scoringdata["LetterCount"] = pd.to_numeric(
            scoringdata["LetterCount"], errors="coerce"
        )
        scoringdata["LetterCount"] = scoringdata["LetterCount"].fillna(0)
        scoringdata["LetterCount"] = scoringdata["LetterCount"].astype(float)

        VARNAME = "LetterCount"
        CAP = 15
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        VARNAME = "EXPSR_COUNT"
        CAP = 5
        scoringdata[f"{VARNAME}_CAP{CAP}"] = scoringdata[VARNAME].apply(
            lambda x: min(x, CAP)
        )

        self.logger.log("Fetching Model")

        modelh = cb.CatBoostRegressor()
        modelh.load_model(
            os.path.join(
                os.path.split(self.sas_scripts_path)[0],
                "Source",
                "CATBoost - Combined - v67.cbm",
            )
        )

        # MISSING NUMERICS WILL BE ASSIGEND -1
        scoringdata.fillna(-1, inplace=True)

        try:
            if (scoringdata["SPEC_CRC"] == -1).all():
                scoringdata["SPEC_CRC"] = scoringdata["SPEC_CRC"].astype(
                    np.int_
                )  ## change here to fix Property
        except:
            pass

        # FLAG CATEGORICAL COLUMNS - NECESSARY TO UNLEACH CATBOOST POWER!
        categorical_features_indices = np.where(scoringdata.dtypes != np.float64)[0]

        # make it a test pool, run through model
        scrpl = cb.Pool(scoringdata, cat_features=categorical_features_indices)

        # DEPENDENT VARIABLE
        yCol = ["service_days"]

        # X VARIABLES - start with those that survived boruta
        xCol = [
            "ADJPOSITIONTITLE",
            "ADJUSTERREPORTINGBRANCH",
            "Construction",
            "DWLG_TOT_LOSS_IN",
            "EXPSR_COUNT_CAP5",
            "EXTR_WALL_DMG_IN",
            "IL_bucket",
            "LetterCount_CAP15",
            "RF_DMG_IN",
            "SPEC_CRC",
            "accountant",
            "alacrity",
            "appraisal",
            "buildingage_rnd",
            "cat_severity_ind",
            "chg_dc_EstimateCompleted_CAP5",
            "chg_dc_ServiceRequestInProgress_CAP6",
            "complaint",
            "condo",
            "drivetime",
            "examiner",
            "expsr_LivingExpenses",
            "expsr_VehicleDamage",
            "expsr_VesselDamage",
            "flag_ISS",
            "foreclosure",
            "forensic",
            "home_inspect_report",
            "identity_theft",
            "incidtyp_Incident",
            "legal",
            "lien",
            "losscaus_DataBreach",
            "losscaus_FireSmoke",
            "losscaus_FoodSpoilage",
            "losscaus_FrozenPipes",
            "losscaus_Hail",
            "losscaus_TreeDebrisOnly",
            "losscaus_VandalismRiotCivilCommt",
            "losscaus_WaterMold",
            "losscaus_Wind",
            "peer_review",
            "pollution",
            "pricing_dispute",
            "public_adjuster",
            "reinspection",
            "reservation_rights",
            "risk_report",
            "service_ContractConnectMan_CAP1",
            "service_IADaily_CAP1",
            "service_LadderAssist_CAP3",
            "structural_engineer",
            "supplement",
            "surge",
            "umpire",
            "water_loss_form",
        ]

        # CREATE X & Y DATA
        x = scoringdata[xCol]
        y = scoringdata[yCol]

        # score model - prob turns 0/1 (predict) to relative probability of 0 and 1
        pred = modelh.predict(scrpl)

        scoringdata["phat"] = pred[:]
        dfs2 = scoringdata[["phat"]]

        # MAKE SURE ALL Xs ARE PREPARED EXACTLY THE SAME WAY AS WHEN THE DATA WAS MODELED
        # THE RECORDS FROM THE ORIGINAL DATASET (df) AND "x series" MUST PRESERVE ORDER INTEGRITY (nth RECORD IN df & x must be the same)
        # CREATE A COPY OF ORIGINAL DATASET
        # MUST CONTAIN ALL RECORDS IN THE SAME ORDER AS THE "x series"
        scored = scoringdata.copy()

        # MAKE A PREDICTION ON ENTIRE Xs
        predAll = modelh.predict(x)

        # APPEND SCORE TO DATASET
        scored["pred"] = predAll[:]

        # make index a column so that can keep in merge below
        scored["drpno"] = scored.index
        scored = scored[["drpno", "pred"]]

        # CREATE A SHAP TREE EXPLAINER FOR THE MODEL
        explainer = shap.TreeExplainer(modelh)

        # CREATE SHAP VALUES FOR ALL Xs
        sValues = explainer.shap_values(x)

        # OVERALL MEAN PREDICTIONS - ALL SHAP VALUES DEVIATE FROM THIS
        meanPred = explainer.expected_value

        # CONVERT SHAP VALUES TO DATAFRAME
        shapDf = pd.DataFrame(sValues, columns=[x.columns.tolist()])

        # ADD ON MEAN PREDICTION
        shapDf["baseline_mean"] = meanPred

        # IGNORE INDEX (NEED TO MAINTAIN ROW SORTING INTEGRITY HERE)
        scored.reset_index(drop=True, inplace=True)
        shapDf.reset_index(drop=True, inplace=True)

        # MERGE ON SHAP VALUES
        scoredShap = pd.concat([scored, shapDf], axis=1, sort=False)

        # EXPORT
        self.logger.log("Exporting Output: model_shap.csv")
        output_file_path = os.path.join(self.lob_output_dir, "model_shap.csv")
        scoredShap.to_csv(output_file_path, index=True)

        # Checking whether the output generated in the designated folder or not.
        if os.path.isfile(output_file_path):
            self.logger.log("Python Model executed successfully")
            self.logger.log("Output file generated: model_shap.csv", color=Fore.YELLOW)

    @calculate_time
    @handle_error
    def step_6(self):
        """
        lob: Property
        script: 6 Import and Prep Python Output v2 Superfile Fixes.sas
        """

        # creating library, that is to be used internally in the SAS script to be executed
        self.sas_client.saslib("propcurr", path=self.propcurr)
        self.sas_client.saslib("src", path=self.src)

        # fetch code from the SAS Script
        with open(
            os.path.join(
                self.sas_scripts_path,
                "6 Import and Prep Python Output v2 Superfile Fixes.sas",
            )
        ) as file:
            code = file.read()

        folder_date = datetime.strptime(self.last_folder, "%m-%d-%Y")

        # passing the values of the different variables that are to be used internally inside the script
        sas_params = {
            "last_folder": self.last_folder,
            "year": folder_date.year,
            "flag": self.flag,
            "output_path_csv": self.propcurr,
        }
        self.logger.log(f"Input parameters to the script: {sas_params}")
        for param, val in sas_params.items():
            self.sas_client.symput(param, val)

        # Submitting SAS code to the SASPY engine
        results_dict = self.sas_client.submit(code)
        sas_log = os.path.join(self.lob_output_dir, "Log_SAS6.txt")
        save_sas_log(sas_log, results_dict["LOG"])

        # Checking whether the output generated in the designated folder or not.
        output_file_paths = [
            os.path.join(self.lob_output_dir, file)
            for file in [
                "QlikSuperfile_output.xls",
                "QlikAdjustments SAS_output.xlsx",
                "regn_adjs.sas7bdat",
            ]
        ]
        if all(map(lambda path: os.path.isfile(path), output_file_paths)):
            self.logger.log("SAS script 6 executed successfully")
            self.logger.log(
                "Output: regn_adjs.sas7bdat, QlikAdjustments SAS_output.xlsx and QlikSuperfile_output.xls",
                color=Fore.YELLOW,
            )
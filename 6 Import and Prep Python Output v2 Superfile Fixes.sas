/************************************************************************************/
/* december 2021 update moves from month to pay period 								*/
/* january 2022 updates to save files for use in step 7 							*/
/* this is the alternate version designed in feb 2022 								*/
/* march 2022 also brought in cat MDA's, will separate them in calibration below 	*/
/************************************************************************************/
/*Testing 2 SAS Script 6: Import and Prep Python Output v2 Superfile Fixes*/
/*
libname propcurr '/ere/local/shared/actuarial/Modeling/Claims/Resource Capacity/Property Adjuster/Refresh 2025/Data Prep/V5-2025';
libname src '/ere/local/shared/actuarial/Share/Claims/WPC/Property/2023/Source';
*/
data WORK.PYTHONRAW;
	infile "&output_path_csv/model_shap.csv" delimiter=',' MISSOVER DSD lrecl=32767 firstobs=2;

	/*
	infile '/ere/local/shared/actuarial/Modeling/Claims/Resource Capacity/Property Adjuster/Refresh 2025/Data Prep/V5-2025/CATBoost - Combined - v67 - Model Shap.csv' delimiter =
	',' MISSOVER DSD lrecl=32767 firstobs=2 ;
	*/
	informat VAR1 best32.;
	informat drpno $8.;
	informat pred best32.;
	informat ADJPOSITIONTITLE best32.;
	informat Construction best32.;
	informat DWLG_TOT_LOSS_IN best32.;
	informat EXPSR_COUNT best32.;
	informat EXTR_WALL_DMG_IN best32.;
	informat IL_bucket best32.;
	informat RF_DMG_IN best32.;
	informat SPEC_CRC best32.;
	informat accountant best32.;
	informat alacrity best32.;
	informat appraisal best32.;
	informat buildingage_rnd best32.;
	informat cat_severity_ind best32.;
	informat chg_dc_AssignmentReopened_CAP2 best32.;
	informat chg_dc_EstimateCompleted_CAP5 best32.;
	informat chg_dc_ServiceRequestCanceled_CA best32.;
	informat chg_dc_ServiceRequestInProgress_ best32.;
	informat complaint best32.;
	informat condo best32.;
	informat drivetime best32.;
	informat examiner best32.;
	informat expsr_LivingExpenses best32.;
	informat expsr_VehicleDamage best32.;
	informat expsr_VesselDamage best32.;
	informat flag_ISS best32.;
	informat foreclosure best32.;
	informat forensic best32.;
	informat home_inspect_report best32.;
	informat identity_theft best32.;
	informat incidtyp_Incident best32.;
	informat legal best32.;
	informat lien best32.;
	informat losscaus_DataBreach best32.;
	informat losscaus_FireSmoke best32.;
	informat losscaus_FoodSpoilage best32.;
	informat losscaus_FrozenPipes best32.;
	informat losscaus_Hail best32.;
	informat losscaus_MechanicalElectrclBrkdw best32.;
	informat losscaus_TreeDebrisOnly best32.;
	informat losscaus_VandalismRiotCivilCommt best32.;
	informat losscaus_WaterMold best32.;
	informat losscaus_Wind best32.;
	informat npr best32.;
	informat peer_review best32.;
	informat pollution best32.;
	informat pricing_dispute best32.;
	informat public_adjuster best32.;
	informat reinspection best32.;
	informat reservation_rights best32.;
	informat risk_report best32.;
	informat service_ContractConnectMan_CAP1 best32.;
	informat service_IADaily_CAP1 best32.;
	informat service_LadderAssist_CAP3 best32.;
	informat structural_engineer best32.;
	informat supplement best32.;
	informat surge best32.;
	informat umpire best32.;
	informat water_loss_form best32.;
	informat zip_density best32.;
	informat baseline_mean best32.;
	format VAR1 best12.;
	format drpno $8.;
	format pred best12.;
	format ADJPOSITIONTITLE best12.;
	format Construction best12.;
	format DWLG_TOT_LOSS_IN best12.;
	format EXPSR_COUNT best12;
	format EXTR_WALL_DMG_IN best12.;
	format IL_bucket best12.;
	format RF_DMG_IN best12.;
	format SPEC_CRC best12.;
	format accountant best12.;
	format alacrity best12.;
	format appraisal best12.;
	format buildingage_rnd best12.;
	format cat_severity_ind best12.;
	format chg_dc_AssignmentReopened_CAP2 best12.;
	format chg_dc_EstimateCompleted_CAP5 best12.;
	format chg_dc_ServiceRequestCanceled_CA best12.;
	format chg_dc_ServiceRequestInProgress_ best12.;
	format complaint best12.;
	format condo best12.;
	format drivetime best12.;
	format examiner best12.;
	format exposure best12.;
	format expsr_LivingExpenses best12.;
	format expsr_VehicleDamage best12.;
	format expsr_VesselDamage best12.;
	format flag_ISS best12.;
	format foreclosure best12.;
	format forensic best12.;
	format home_inspect_report best12.;
	format identity_theft best12.;
	format incidtyp_Incident best12.;
	format legal best12.;
	format lien best12.;
	format losscaus_DataBreach best12.;
	format losscaus_FireSmoke best12.;
	format losscaus_FoodSpoilage best12.;
	format losscaus_FrozenPipes best12.;
	format losscaus_Hail best12.;
	format losscaus_MechanicalElectrclBrkdw best12.;
	format losscaus_TreeDebrisOnly best12.;
	format losscaus_VandalismRiotCivilCommt best12.;
	format losscaus_WaterMold best12.;
	format losscaus_Wind best12.;
	format npr best12;
	format peer_review best12.;
	format pollution best12.;
	format pricing_dispute best12.;
	format public_adjuster best12.;
	format reinspection best12.;
	format reservation_rights best12.;
	format risk_report best12.;
	format service_ContractConnectMan_CAP1 best12.;
	format service_IADaily_CAP1 best12.;
	format service_LadderAssist_CAP3 best12.;
	format structural_engineer best12.;
	format supplement best12.;
	format surge best12.;
	format umpire best12.;
	format water_loss_form best12.;
	format zip_density best12.;
	format baseline_mean best12.;
	input
		VAR1
		drpno
		pred
		ADJPOSITIONTITLE
		Construction
		DWLG_TOT_LOSS_IN
		EXPSR_COUNT
		EXTR_WALL_DMG_IN
		IL_bucket
		RF_DMG_IN
		SPEC_CRC
		accountant
		alacrity
		appraisal
		buildingage_rnd
		cat_severity_ind
		chg_dc_AssignmentReopened_CAP2
		chg_dc_EstimateCompleted_CAP5
		chg_dc_ServiceRequestCanceled_CA
		chg_dc_ServiceRequestInProgress_
		complaint
		condo
		drivetime
		examiner
		exposure
		expsr_LivingExpenses
		expsr_VehicleDamage
		expsr_VesselDamage
		flag_ISS
		foreclosure
		forensic
		home_inspect_report
		identity_theft
		incidtyp_Incident
		legal
		lien
		losscaus_DataBreach
		losscaus_FireSmoke
		losscaus_FoodSpoilage
		losscaus_FrozenPipes
		losscaus_Hail
		losscaus_MechanicalElectrclBrkdw
		losscaus_TreeDebrisOnly
		losscaus_VandalismRiotCivilCommt
		losscaus_WaterMold
		losscaus_Wind
		npr
		peer_review
		pollution
		pricing_dispute
		public_adjuster
		reinspection
		reservation_rights
		risk_report
		service_ContractConnectMan_CAP1
		service_IADaily_CAP1
		service_LadderAssist_CAP3
		structural_engineer
		supplement
		surge
		umpire
		water_loss_form
		zip_density
		baseline_mean 
	;
run;

/* Assign / Create Reason Codes */
/* Records: 267,611 */
data python2;
	set WORK.PYTHONRAW (drop=var1);
	Loss = sum(DWLG_TOT_LOSS_IN
		,EXTR_WALL_DMG_IN
		,IL_bucket
		,RF_DMG_IN
		,SPEC_CRC
		,cat_severity_ind
		,losscaus_DataBreach
		,losscaus_FireSmoke
		,losscaus_FoodSpoilage
		,losscaus_FrozenPipes
		,losscaus_Hail
		,losscaus_TreeDebrisOnly
		,losscaus_VandalismRiotCivilCommt
		,losscaus_WaterMold
		,losscaus_Wind
		,service_ContractConnectMan_CAP1
		,service_IADaily_CAP1
		,service_LadderAssist_CAP3
		);
	Exp = sum(Construction
		,EXPSR_COUNT_CAP5
		,LetterCount_CAP15
		,buildingage_rnd
		,chg_dc_EstimateCompleted_CAP5
		,chg_dc_ServiceRequestInProgress_
		,expsr_LivingExpenses
		,expsr_VehicleDamage
		,expsr_VesselDamage
		,incidtyp_Incident
		);
	Location = sum(ADJUSTERREPORTINGBRANCH
		,ADJPOSITIONTITLE
		,drivetime
		);
	Investigation = sum(accountant
		,alacrity
		,appraisal
		,complaint
		,condo
		,examiner
		,flag_ISS
		,foreclosure
		,forensic
		,home_inspect_report
		,identity_theft
		,legal
		,lien
		,peer_review
		,pollution
		,pricing_dispute
		,public_adjuster
		,reinspection
		,reservation_rights
		,risk_report
		,structural_engineer
		,supplement
		,surge
		,umpire
		,water_loss_form
		);
	shap_pred = sum(baseline_mean
		,Loss
		,Exp
		,Location
		,Investigation
		);
	check = round(shap_pred - pred,.001);
run;

/* Import data from Personal Property (HO) */
/* Records: 93,502 */
PROC SQL;
	CREATE TABLE for_report_ho As
		Select a.svc_req_nr
			,A.ADJUSTERNAME	
			,A.ADJUSTERNR
			,A.ADJPOSITIONTITLE	
			,A.ADJUSTERREPORTINGBRANCH	
			, a.service_days
			, a.EVNT_DT as complete_dt format mmddyy10.
			, max(B.pred,0) as model_elaps
			,b.loss
			,b.exp as exposure
			,b.Location
			,b.Investigation

		From propcurr.pp_services7_report as A left join python2 as B
			on compress(a.svc_req_nr) = compress(b.drpno)
	;
QUIT;

/* Import data from Commercial Property (CP) */
/* Records: 11,868 */
PROC SQL;
	CREATE TABLE for_report_cp As
		Select a.svc_req_nr
			,A.ADJUSTERNAME	
			,A.ADJUSTERNR
			,A.ADJPOSITIONTITLE	
			,A.ADJUSTERREPORTINGBRANCH	
			, a.service_days
			, a.EVNT_DT as complete_dt format mmddyy10.
			, max(B.pred,0) as model_elaps
			,b.loss
			,b.exp as exposure
			,b.Location
			,b.Investigation

		From propcurr.cp_services7_report as A left join python2 as B
			on compress(a.svc_req_nr) = compress(b.drpno)
	;
QUIT;

/* Combine (CONCAT) Personal and Commercial Property data */
/* Records: 105,370 */
data for_report;
	set for_report_ho for_report_cp;
run;

/* Append Pay Period Data */
/* Records: 105,370 */
PROC SQL;
	CREATE TABLE for_report As
		Select A.*
			, B.payperiod
		From for_report as A left join src.payperiods as B
			on A.complete_dt >= B.paystart
			and A.complete_dt <= B.payend
	;
QUIT;

/* Retain only records after a specific Completed Data (Optional) */
/* Records: 105,370 */
data for_report;
	set for_report;
	where complete_dt > mdy(12,31,17);
run;

/* Take individual means early */
/* Records: 12,344 */
proc means data= for_report noprint nway missing;
	class ADJUSTERNR ADJPOSITIONTITLE ADJUSTERREPORTINGBRANCH payperiod;
	var model_elaps loss exposure Location Investigation;
	output out= adj_prop (drop = _type_ ) mean=;
	where not missing(ADJUSTERNR);
run;

/* replace this with a rolling 12 months */
/*JOIN ON DATA WHERE CALENDAR DATE IN RIGHT WINDOW - CAREFUL WITH HOW YOU PLAY WITH DAYS AND SIGNS*/
/*create  UNIQUE COMBOS*/
/* Records: 158 */
proc sql;
	create table
		YE
	as select distinct
		ADJPOSITIONTITLE,
		payperiod
	from
		adj_prop
	;
quit;

/* Records: 158 */
proc sql;
	create table
		cwppd_roll
	as select distinct
		YE.ADJPOSITIONTITLE,
		YE.payperiod,
		mean(model_elaps) as model_elaps_roll
	from YE left join adj_prop b
		on YE.ADJPOSITIONTITLE = b.ADJPOSITIONTITLE
		and b.payperiod > intnx('year',ye.payperiod,-1,'sameday')
		and  b.payperiod <= ye.payperiod
	group by
		YE.ADJPOSITIONTITLE,
		YE.payperiod
	;
quit;

/* Records: 12,344 */
PROC SQL;
	CREATE TABLE ind_report As
		Select a.ADJUSTERNR
			, a.ADJPOSITIONTITLE 
			, a.ADJUSTERREPORTINGBRANCH 
			, a.payperiod
			, year(a.payperiod) as year
			, a.model_elaps as adj_avg
			, a._freq_ as records
			, a.loss ,a.exposure ,a.Location ,a.Investigation
			, b.model_elaps_roll 
			, a.model_elaps/b.model_elaps_roll as adj_to_cw
		From adj_prop as A left join cwppd_roll as B
			on A.ADJPOSITIONTITLE = B.ADJPOSITIONTITLE
			and a.payperiod = b.payperiod
	;
QUIT;

/* force adjustments to be uniform ranging from -10% to +10% */
proc sort data=ind_report;
	by ADJPOSITIONTITLE year;
run;

/* Records: 12,344 */
proc rank data=ind_report out=ind_report groups=21;
	var adj_to_cw;
	by ADJPOSITIONTITLE year;
	ranks adj_to_cw_n;
run;

data ind_report;
	set ind_report;
	unif = (adj_to_cw_n - 10); /* shift range to -10 to +10 */
	unif_adj = unif/100+1;
run;

/* Make adjustement raw value, rather than capping it at +- 10% */

/*
data ind_report;
set ind_report;
unif_adj = adj_to_cw;
run;
*/

/* Rank the four Reason Codes */
proc rank data=ind_report out=ind_report groups=3;
	var loss;
	by ADJPOSITIONTITLE year;
	ranks loss_r;
run;

proc rank data=ind_report out=ind_report groups=3;
	var exposure;
	by ADJPOSITIONTITLE year;
	ranks exposure_r;
run;

proc rank data=ind_report out=ind_report groups=3;
	var Location;
	by ADJPOSITIONTITLE year;
	ranks Location_r;
run;

proc rank data=ind_report out=ind_report groups=3;
	var Investigation;
	by ADJPOSITIONTITLE year;
	ranks investigation_r;
run;

/*46,578*/
data ind_report;
	set ind_report;
	length region $10.;

	if ADJUSTERREPORTINGBRANCH = 'Columbus' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Roanoke' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Charlotte' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Silver Spring' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Hagerstown' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Tennessee' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Philadelphia' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Murrysville' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Harrisburg' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Wisconsin' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Erie' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Allentown' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Indiana' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'New York' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'West Virginia' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Richmond' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Pittsburgh' then
		region = 'Northeast';
	else if ADJUSTERREPORTINGBRANCH = 'Raleigh' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Fort Wayne' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Illinois' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Canton' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Kentucky' then
		region = 'West';
	else if ADJUSTERREPORTINGBRANCH = 'Waynesboro' then
		region = 'Southeast';
	else if ADJUSTERREPORTINGBRANCH = 'Claims' then
		region = 'Claims';
run;

/* export - no longer transpose since need to keep details */
data ind_out;
	set ind_report;
	keep ADJUSTERNR	
		ADJUSTERREPORTINGBRANCH	
		payperiod	
		ADJPOSITIONTITLE
		unif_adj
		loss_r
		exposure_r
		Location_r
		investigation_r;
run;

data propcurr.ind_out;
	set ind_out;
run;

/* Sort the Data */
proc sort data=ind_report;
	by ADJUSTERNR region ADJUSTERREPORTINGBRANCH payperiod ADJPOSITIONTITLE;
run;

/* Rename Adjuster Position Titles */
data ind_report;
	set ind_report;

	if adjpositiontitle in('Property Specialist') then
		adjpositiontitle = 'Property Claims Specialist';

	if adjpositiontitle in('Sr Property Specialist') then
		adjpositiontitle = 'Sr Property Claims Specialist';
run;

PROC SQL;
	CREATE TABLE qa_completed As
		Select b.EMP_ID
			,b.JOB_TTL_FULL
			,B.RPT_ENTITY
			,b.Region
			,B.Payperiodend_dt
			,b.NewServices 	
			,b.NewExposures  	
			,b.OpenExposures	
			,b.CompletedExposures
			,b.Total_Hours
		From propcurr.hcoutput as b
	;
QUIT;

/*42462*/
proc sort data= qa_completed;
	by EMP_ID RPT_ENTITY Region Payperiodend_dt JOB_TTL_FULL;
run;

/* transpose wide to long */
proc transpose data=qa_completed out=qa_completed_w /*prefix=adj*/;
	by EMP_ID RPT_ENTITY Region Payperiodend_dt JOB_TTL_FULL Total_Hours;
	var NewServices -- CompletedExposures;
run;

/*			data ind_report2;*/
/*				set ind_report;*/
/*				if adj_pos_dc = 'Material Damage Adjuster' */
/*					then adj_pos_dc = 'Field Adjuster';*/
/*			run;*/
/* merge */
PROC SQL;
	CREATE TABLE ind_report2 As
		Select b._NAME_ as WL_STS_TYP_DC
			,b.EMP_ID
			,b.Region as Adjuster_Region
			,b.RPT_ENTITY
			,b.JOB_TTL_FULL
			,b.Payperiodend_dt as payperiod
			,b.Total_Hours
			,"MB" as EmpID_PP /*MB will fill */

	,b.col1 as WorkCount
	,a.unif_adj
	,a.loss_r
	,a.exposure_r
	,a.location_r
	,a.investigation_r
	From qa_completed_w as b
		left join ind_report as a
			on 	b.EMP_ID = a.ADJUSTERNR
			and	B.RPT_ENTITY = a.ADJUSTERREPORTINGBRANCH
			and b.JOB_TTL_FULL = a.ADJPOSITIONTITLE
			and B.Payperiodend_dt =	a.PayPeriod
	;
QUIT;

data ind_report2;
	set ind_report2;

	if unif_adj = . then
		unif_adj = 1;

	if loss_r = . then
		loss_r = 1;

	if exposure_r = . then
		exposure_r = 1;

	if location_r = . then
		location_r = 1;

	if investigation_r = . then
		investigation_r = 1;
	where not missing(WorkCount);
run;

/* Branch Adjustments - Roll up to (branch) using hours as weight */
proc means data= ind_report2 noprint nway missing;
	class RPT_ENTITY JOB_TTL_FULL payperiod;
	var unif_adj;
	wgt Total_Hours;
	output out= br_adjs (drop = _freq_ _type_) mean=;
run;

data br_adjs;
	set br_adjs;

	if unif_adj = . then
		unif_adj = 1;
run;

data propcurr.br_adjs;
	set br_adjs;
run;

/* Region Adjustments - Roll up to (region) using hours as weight */
proc means data= ind_report2 noprint nway missing;
	class Adjuster_Region JOB_TTL_FULL payperiod;
	var unif_adj;
	wgt Total_Hours;
	output out= regn_adjs (drop = _freq_ _type_) mean=;
run;

data regn_adjs;
	set regn_adjs;

	if unif_adj = . then
		unif_adj = 1;
run;

data propcurr.regn_adjs;
	set regn_adjs;
run;

/* cat is blank since we have no hours to weight with */
/* create the mega-file for qlik */
/* make short version of the services for ease of transpose */
data qlik_ind;
	set ind_report;
run;

/* transpose individual table */
proc sort data= qlik_ind;
	by ADJUSTERNR payperiod region ADJUSTERREPORTINGBRANCH ADJPOSITIONTITLE;
run;

/* merge branch stuff */
/* Records: 12,344 */
PROC SQL;
	CREATE TABLE qlik_all As
		Select A.*
			, B.unif_adj as adj_br
		From qlik_ind as A left join br_adjs as B
			on A.ADJUSTERREPORTINGBRANCH = B.RPT_ENTITY
			and A.ADJPOSITIONTITLE = B.JOB_TTL_FULL
			and a.payperiod = b.payperiod
	;
QUIT;

/* merge region stuff */
/* Records: 12,344 */
PROC SQL;
	CREATE TABLE qlik_all As
		Select A.*
			, B.unif_adj as adj_rgn
		From qlik_all as A left join regn_adjs as B
			on A.region = B.Adjuster_region
			and A.ADJPOSITIONTITLE = B.JOB_TTL_FULL
			and a.payperiod = b.payperiod
	;
QUIT;

/* 41,364 */
/* merge to hours / counts data */
/* start with hours data from mb and merge our stuff */
PROC SQL;
	CREATE TABLE qlik_final As
		Select 
			A.Region
			,a.RPT_ENTITY
			,a.JOB_TTL_FULL
 			,a.JOB_TTL
			,a.EMP_NM
			,a.EMP_ID
			,a.SPVS_NM
			,a.SPVS_EMP_ID
			,a.DISCIPLINE
			,a.DISC_SEC
			,a.WRK_CLASS
			,a.LEADER_NM
			,a.LEADER_EMP_ID
			,a.PRIM_ROL_NM
			,a.PayperiodEnd
			,a.EmpIDPPE
			,a.Payperiodend_dt
			,Year(a.Payperiodend_dt) as year
			,Month(a.Payperiodend_dt) as month
			,a.EmpIDPPE_dt

			/*	counts*/

	,a.NewServices 
	,a.NewExposures  	
	,a.OpenExposures	
	,a.CompletedExposures

	/*hours*/

	,a.Total_Hours
	,a.TotalPTOHrsPaid
	,a.TotalOTHrsPaid

	/* ind target */

	,b.unif_adj

	/* ind rank  */

	,b.loss_r
	,b.exposure_r
	,b.location_r
	,b.investigation_r

	/* branch adjustments */

	, b.adj_br

	/* region adjustments */

	, b.adj_rgn

	From propcurr.hcoutput as A left join qlik_all as B
		on b.ADJUSTERNR = a.EMP_ID
		and b.ADJPOSITIONTITLE = a.JOB_TTL_FULL
		and b.ADJUSTERREPORTINGBRANCH = a.RPT_ENTITY
		and b.payperiod = a.Payperiodend_dt
	;
QUIT;

/* fill in 1.0s */
data qlik_final (drop=i);
	set qlik_final;

	/* file in 1.00 for missing factors */
	array N[*] unif_adj --  adj_rgn;

	do i=1 to hbound(N);
		if N[i]=. then
			N[i]=1;
	end;
run;

/* new request 'Qlik Adjustments 4.19.22 														*/
/* MB created specs. basically the current adjustment file (service level) with closed counts 	*/
/* transpose completed services file */
PROC SQL;
	CREATE TABLE qa_completed As
		Select b.EMP_ID
			,b.JOB_TTL_FULL
			,B.RPT_ENTITY
			,b.Region
			,B.Payperiodend_dt
			,b.NewServices 	
			,b.NewExposures  	
			,b.OpenExposures	
			,b.CompletedExposures
		From propcurr.hcoutput as b
	;
QUIT;

/*42462*/
proc sort data= qa_completed;
	by EMP_ID RPT_ENTITY Region Payperiodend_dt JOB_TTL_FULL;
run;

/* transpose wide to long */
proc transpose data=qa_completed out=qa_completed_w /*prefix=adj*/;
	by EMP_ID RPT_ENTITY Region Payperiodend_dt JOB_TTL_FULL;
	var NewServices -- CompletedExposures;
run;

/*			data ind_report2;*/
/*				set ind_report;*/
/*				if adj_pos_dc = 'Material Damage Adjuster' */
/*					then adj_pos_dc = 'Field Adjuster';*/
/*			run;*/
/* merge */
PROC SQL;
	CREATE TABLE qlik_adj1 As
		Select distinct b._NAME_ as WL_STS_TYP_DC
			,b.EMP_ID
			,b.Region 
			,b.RPT_ENTITY
			,b.JOB_TTL_FULL
			,b.Payperiodend_dt 
			,"MB" as EmpID_PP /*MB will fill */

	,b.col1 as WorkCount
	,a.unif_adj
	,a.loss_r
	,a.exposure_r
	,a.location_r
	,a.investigation_r
	From qa_completed_w as b
		left join ind_report2 as a
			on 	b.EMP_ID = a.EMP_ID
			and	B.RPT_ENTITY = a.RPT_ENTITY
			and b.JOB_TTL_FULL = a.JOB_TTL_FULL
			and B.Payperiodend_dt =	a.PayPeriod
	;
QUIT;

proc sort data= qlik_adj1;
	by EMP_ID RPT_ENTITY Region Payperiodend_dt JOB_TTL_FULL;
run;

/* 297234 */
data qlik_adj1;
	set qlik_adj1;

	if unif_adj = . then
		unif_adj = 1;
	where not missing(WorkCount);
run;

/* Create Excel Output File */
/* Records: 487 */
proc export data=qlik_final 
	outfile="&output_path_csv./QlikSuperfile.xlsx"
	dbms=xlsx
	replace;
run;

/* Create Excel Output File */
/* Records: 1,804 */
proc export data=qlik_adj1 
	outfile="&output_path_csv./QlikAdjustments SAS.xlsx"
	dbms=xlsx
	replace;
run;

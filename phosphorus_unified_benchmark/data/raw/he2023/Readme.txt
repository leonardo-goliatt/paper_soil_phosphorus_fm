Variables labels and units in the data frames:

VARIABLE 	UNIT	LABELS
LONGITUDE	°	longitude
LATITUDE	°	latitude
MAT	℃	mean annual temperature
MAP	mm	mean annual precipitation
ELEVATION	m above sea level	elevation
DEPTH	cm	soil depth
CLAY	g kg-1	soil clay content 
SILT	g kg-1	soil silt content
SAND	g kg-1	soil sand content
PH		soil pH
SOC	g kg-1	soil organic carbon concentration
TN	g kg-1	soil total nitrogen concentration
C_N		soil organic carbon to total nitrogen ratio
Total_P	mg kg-1	soil total phosphorus concentration

##NOTE:
1. All valuse in the raw.dat data frame were collected from literature.

2. The rf.training.dat data frame was used to train model, in which missing values were complemented via extracting from gridded global maps (Table S1).  

3. The predictors.dat_0.5D data frame includes predictors used to predict global soil pools concentration map. Note that the covstack.dat data frame provides predictors in 0.5 ° * 0.5 ° here. 

4. R.script file provides R codes to generate results in the main text, e.g. training random forest model, generate global maps of  P pools and standard error.

5. Global maps of soil P pool concentrations at  0 cm, 10 cm, 20 cm, 30 cm, and 100 cm, respectively. 

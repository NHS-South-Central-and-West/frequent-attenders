# functions to make Orbital's SQL compatible with 2016 SQL Server
# that we have in-house.

# if something is missing, add a function for it and then add it to the pipe in adapt_sql()

from dotenv import load_dotenv
import os

load_dotenv()

DATABASE = os.getenv("DATABASE")

JUST_THE_TABLE = os.getenv("JUST_THE_TABLE")

# Orbital needs JUST_THE_TABLE as input, but then tries putting it back in
# the SQL it produces. SQL server needs the [d].[s].[t] format. Orbital also
# puts [] around whatever is passed to it, hence the need to trim that off
# the table name that gets reinserted.
TABLE_NAME_FOR_REINSERTION = os.getenv("TABLE_NAME_FOR_REINSERTION")

REPLACE_GREATEST_UDF = os.getenv("REPLACE_GREATEST_UDF")

PREDICTIONS_STORED_PROCEDURE = os.getenv("PREDICTIONS_STORED_PROCEDURE")

# set up a user-defined pipe-style chaining function.
def _pipe(sql, *funcs):
    for func in funcs:
        sql = func(sql)
    return sql

#------------------------------------------------------------#
# any functions required to make the Orbital SQL output
# compatible with 2016 SQL Server go here: 

def replace_greatest(sql):

    sql = sql.replace('GREATEST',REPLACE_GREATEST_UDF)

    return sql

def reinsert_full_table(sql):
    
    sql = sql.replace(JUST_THE_TABLE,TABLE_NAME_FOR_REINSERTION)

    return sql

def insert_select_all(sql):
    
    insertion_string = " *, "

    sql = sql[:6] + insertion_string + sql[6:] # i.e. after "SELECT"

    return sql

# this next one creates a CTE that brings through the original values for the
# target i.e. the frequent_attender column. A CTE helps, because 

def target_cte(sql):

    insertion_string_1 = '''
    WITH target AS (

    SELECT [frequent_attender] FROM [Analyst_SQL_Area].[Spec].[SAT_Hack_ECDS_Final]

    )

    '''

    insertion_string_2 = ' target.[frequent_attender], '

    sql = insertion_string_1 + sql[:6] + insertion_string_2 + sql[6:]

    return sql

#------------------------------------------------------------#

# the function that will apply the processing pipeline to the
# SQL output from Orbital:

def adapt_sql(sql):
    sql = _pipe(
        sql,
        replace_greatest,
        reinsert_full_table,
        # insert_select_all,
        target_cte
    )
    return sql

#------------------------------------------------------------#

# create or alter stored procedures

def create_alter_predictions_stored_procedure(sql):

   sp = f'''
    USE {DATABASE}
    GO

    CREATE OR ALTER {PREDICTIONS_STORED_PROCEDURE}

    AS

   {sql}
   '''

   return sp

#------------------------------------------------------------#

# create or alter view

def create_alter_predictions_view(sql):

   vw = f'''
    USE {DATABASE}
    GO

    CREATE OR ALTER VIEW {PREDICTIONS_VIEW}

    AS

   {sql}
   '''

   return vw


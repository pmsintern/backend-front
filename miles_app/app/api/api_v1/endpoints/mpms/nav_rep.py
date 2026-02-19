import io, zipfile
from typing import Any
from datetime import date, datetime
import polars as pl
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
# from fastapi.encoders import jsonable_encoder

# from app import crud, models, schemas
from app.api import deps
from app.utils.util import create_excel

router = APIRouter()


@router.get("/nav_bal_rep")
async def nav_bal_rep(
    *,
    db: Session = Depends(deps.get_pms_db),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    nav_bal_sql = text(f"""
                            select A.BackOfficeCodeEquity, A.client_code, custbrokacno, nseparticipantcode, pan_no, ClientName, 
                            E.SchemeName AS SchemeCodename , ('"' + C.DP_ID + C.accountNo) AS DP_ID, Active, 
                            FORMAT(Activedate, 'dd-MM-yyyy') AS Activedate, a.Omnibus AS P_NP, 
                            FORMAT(D.NavAsOn, 'dd-MM-yyyy') AS NavAsOn, (isnull(D.Nav,0)) as CurrentNav, (isnull(CASE WHEN D.BrokerBalance > 0 THEN 0 ELSE 
                            D.BrokerBalance END,0)) as BrokerBalance, (isnull(D.BankBalance, 0)) as BankBalance from HDR_Client A 
                            INNER JOIN HDR_client_Activate B on A.client_code = B.client_code 
                            INNER JOIN HDR_Scheme E on A.SchemeCode=E.SchemeCode 
                            LEFT JOIN HDR_DPMast C ON A.client_code = C.client_code 
                            INNER JOIN hist_clientnav (nolock) D on D.ClientCode = A.client_code 
                            WHERE A.SubBrokerCode IS NOT NULL AND DefaultAC = 'Y' AND D.navason = '{to_date}' AND
                                (
                                    (A.active = 'A')                                 -- Scenario 1
                                    OR
                                    (A.active = 'C' AND B.date >= '2025-01-01')      -- Scenario 2
                                )
                            ORDER BY SCHEMECODENAME, CLIENTNAME, P_NP
                        """)
    nav_bal_df = pl.read_database(nav_bal_sql, db)

    # print(nav_bal_df.head(5))
    if nav_bal_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([nav_bal_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': f'attachment; filename="NAV and CASH Balance(PMS){to_date}.csv"'})


@router.get("/daily_client_nav")
async def daily_client_nav(
    *,
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date())
) -> Any:
    daily_nav_sql = text(f"""
                            Select BackOfficeCodeEquity AS BOCODE, nseparticipantcode AS CPCODE, custbrokacno AS CUSTODYCODE, 
                            A.client_code, pan_no AS PAN, ClientName, D.SchemeName AS SchemeName, Active, 
                            FORMAT(Activedate, 'dd-MM-yyyy') AS Activedate, City, E.Status_desc, 
                            FORMAT(c.navason, 'dd-MM-yyyy') AS NAV_DATE, c.Nav AS NAV_VALUE from HDR_Client A 
                            Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode 
                            Inner JOIN [HDR_Client_Status] E on A.status_code = E.status_code 
                            Inner JOIN hist_clientnav (nolock) C on A.Client_Code= C.clientcode 
                            where SubBrokerCode IS NOT NULL and SchemeName not like 'ZZ%' AND 
                            c.navason >= '{from_date}' AND C.NAV > 10.00 
                            ORDER BY SCHEMENAME, ClientName ASC;
                        """)
    daily_nav_df = pl.read_database(daily_nav_sql, db)

    # print(daily_nav_df.head(5))
    if daily_nav_df.is_empty():
        raise HTTPException(status_code=404, detail="Data not found")        
    return StreamingResponse(iter([daily_nav_df.write_csv()]), media_type="application/csv", \
                            headers={'Content-Disposition': 'attachment; filename="Daily Client NAV(PMS).csv"'})


@router.get("/alpha_fund_accounting")
async def alpha_fund_acc(
    *,
    db: Session = Depends(deps.get_pms_db),
    from_date: date = Query(deps.get_current_date()),
    to_date: date = Query(deps.get_current_date())
) -> Any:
    cutodian_files = []
    date_str = datetime.now().strftime("%d%m%Y")
    daily_client_nav_sql = text(f"""
                            select c.BACKOFFICECODEEQUITY as "Client Code", 
                            C.ClientName  as "Client Name", 
                            D.StancyCode AS "StrategyCode", 
                            D.SchemeName  as "StrategyName", 
                            D.SchemeName  AS "ModelName", 
                            C.pan_no as "AP Code", 
                            E.navason as NAV_DATE	,
                            E.NAV AS NAV_VALUE


                            from HDR_CLIENT C 
                            Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode
                            INNER JOIN hist_clientnav E ON C.CLIENT_CODE = E.CLIENTCODE
                            where C.SchemeCode in(16,15) and E.nav <> 0 
                            order by c.client_code, E.navason
                        """)
    daily_client_nav_df = pl.read_database(daily_client_nav_sql, db)

    client_master_sql = text(f"""
                            select * from 
                            (Select 
                            A.pan_no as [Client Code], 
                            case when g.sex = 'M' then 'Mr' 
                                when g.sex = 'F' then 'Mrs' 
                                else 'M/s' end AS [Title], 
                            A.ClientName AS [First name], 
                            '' AS [Middle name], 
                            '' AS [Last name], 
                            case when g.sex = 'M' then 'Male' 
                                when g.sex = 'F' then 'Female' 
                                else 'Other' end AS [Gender], 
                            A.date_of_birth as [Date of birth],
                            case when G.MaritalStatus = 'M' then 'Married' 
                                when G.MaritalStatus = 'U' then 'Single' 
                                else 'Others' end as [Marital status], 
                            '' AS  [BSE Star UCC], 
                            'Rupee' as [Currency], 
                            A.pan_no as [Tax id], 
                            CASE 
                                WHEN J.OccupationDesc = 'Service-Pvt. Sector' THEN  'PrivateSector'
                                ELSE J.OccupationDesc END as [Occupation],  
                            'Indian' as Nationality,	
                            'True' as [Family/Group], 
                            Case 
                                when f.familyhead = 0 then 'False' 
                                When f.familyhead = 1 then 'True' 
                                else '' end as [Head of Family], 
                            'True' as [KYC valid], 
                            Case 
                                when A.POOLACCOUNT = 0 then 'NonResident' 
                                When A.POOLACCOUNT = 1 then 'Resident' 
                                else '' end AS [Tax status], 
                            Case 
                                when A.POOLACCOUNT = 0 then 'NonResident' 
                                When A.POOLACCOUNT = 1 then 'Resident' 
                                else '' end AS [Domicile],
                            Case 
                                when E.Status_desc = 'Individual Resident' then 'Individual' 
                                when E.Status_desc = 'Individual Non Resident' then 'Individual' 
                                When E.Status_desc <>  'Individual Resident'  then 'NonIndividual' 
                                else '' end AS [Client Type], 
                            Case 
                                when K.Status_desc = 'Individual Resident' then 'Individual' 
                                When k.Status_desc =  'Corporate Resident'  then 'Corporate' 
                                When k.Status_desc =  'Individual Non Resident'  then 'Individual' 
                                else '' end  AS [Client category], 
                            Case 
                                when a.Country = 'India' then '+91' 
                                else  ''  end As[country code],
                            A.mobile_no as [Mobile number], 
                            A.email as [Email], 
                            a.address1 as [Address line 1], 
                            isnull(a.address2,'') as [Address line 2], 
                            A.[City], 
                            a.[state], 
                            isnull(a.[Country],'') AS COUNTRY, 
                            a.pin as [Pincode],
                            'False' as [Add Bank], 
                            '' as [Bank Name],
                            '' as [Branch name],	
                            '' as [Account holder name],	
                            '' as [Account number]	,
                            '' as [Account type],	
                            'Rupee' as [Reporting Currency],	
                            '' as [IFSC Code],	
                            '' as [MICR Code],	
                            '' as [Swift Code],	
                            '' as [Bank Address Line 1],	
                            '' as [Bank Address line 2],	
                            '' as [Bank City],	
                            '' as [Bank State],	
                            '' as [Bank Postal code],	
                            isnull(G.SpouseName,'') as [Spouse name],	
                            isnull(G.DobSpouse,'') as [Spouse DOB],
                            isnull(G.WeddingAnn,'') as [Anniversary date],	
                            G.EducationalQualification as [Qualification],	
                            '' as [Work experience],	
                            '' as [Organization Name],	
                            '' as [Employer ID],	
                            '' as [Industry Type],	
                            '' as [Address of organization],	
                            '' as [Aadhaar],
                            '' as [Place of birth],
                            '' as [Country of birth],	
                            '' as [Gross annual income],
                            '' as [Source of wealth],	
                            '' as [Estimated Financial wealth],
                            'False' as [Political Exposure],	
                            '' as [Aml Certified],	
                            '' as [Secondary Email],	
                            '91' as [Mobile Country Code],	
                            A.offMobile  as [Secondary Mobile],
                            A.pan_no as [User Name],
                            RANK () OVER (PARTITION BY A.pan_no ORDER BY A.client_code desc ) AS Rank_no 

                            from HDR_Client A
                            INNER JOIN hdr_clientHEAD F ON a.head_clientcode = F.Client_code
                            INNER JOIN DTL_ClientHeadIndividual G ON F.CLIENT_CODE = G.ClientCode
                            Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode  
                            INNER JOIN [HDR_Client_Status] E on A.status_code = E.status_code 
                            Left JOIN Dtl_CommonBank H  ON A.defaultBankac = H.AccountCode   
                            Left JOIN HDR_CommonBank I ON H.Bankcode = I.BankCode
                            Left JOIN [HDR_Occupation] J ON G.Occupationcode = J.Code 
                            Left JOIN [HDR_Client_Status] K ON A.status_code = K.status_code
                            where --a.active = 'A' AND 
                            a.ActiveDate >= '{from_date}' and 
                            A.SchemeCode IN (15,16) AND 
                            a.SubBrokerCode IS NOT NULL --and E.Status_desc not like '%non%' 
                            )X  where x.Rank_no = 1  
                        """)
    client_master_df = pl.read_database(client_master_sql, db)
    
    portfolio_sql = text(f"""
                        select 	
                        A.PAN_NO AS [Client Code],	
                        B.SchemeName AS 	[Model Code],	
                        A.BACKOFFICECODEEQUITY AS 	[Client Strategy Code],	
                        A.custbrokacno AS 	[Custodian Portfolio Code],
                        A.BACKOFFICECODEEQUITY  AS 	[FA Account Number],
                        A.ACTIVEDATE AS [Start Date], 
                        CASE 
                            WHEN A.PORTTYPE = 'D' THEN 'Discretionary' 
                            WHEN A.PORTTYPE = 'N' THEN 'Nondiscretionary' 
                            ELSE '' end AS 	[Portfolio Type],
                        CASE 
                            WHEN A.ACTIVE = 'A' THEN 'Active' 
                            WHEN A.ACTIVE = 'C' THEN 'Closed' 
                            ELSE '' end  AS 	[Account Status],
                        CASE 
                            WHEN A.POOLACCOUNT = '0' THEN 'Individual' 
                            WHEN A.POOLACCOUNT = '1' THEN 'Pool' 
                            ELSE '' end  AS 	[Mode Of Operation],	
                        CASE 
                            WHEN A.POOLACCOUNT = '0' THEN 'Individual' 
                            WHEN A.POOLACCOUNT = '1' THEN 'Pool' 
                            ELSE '' end  AS 	[Trading Mode],
                        CASE 
                            WHEN A.POOLACCOUNT = '0' THEN 'Individual' 
                            WHEN A.POOLACCOUNT = '1' THEN 'Pool' 
                            ELSE '' end  AS 	[Fund Settlement Mode],
                        CASE 
                            WHEN A.POOLACCOUNT = '0' THEN 'Individual' 
                            WHEN A.POOLACCOUNT = '1' THEN 'Pool' 
                            ELSE '' end  AS 	[Stock Settlement Mode],
                        'True' AS 	[POA On Bank], 
                        'True' AS	[POA On Demat],	
                        'True' AS 	[POA On MF],
                        '' AS 	[Broker Name],	
                        CASE 
                            WHEN A.POOLACCOUNT = '1' THEN  '' 
                            ELSE A.BACKOFFICECODEEQUITY END AS [Broker Trading Account Number],
                        A.nseparticipantcode AS [CP Code],
                        '' AS  [Bank Name],
                        '' AS 	[Bank AddressLine1],
                        'Active' AS 	[Bank Account Status],
                        '' AS 	[Bank AddressLine2],
                        '' as [Bank City],
                        '' AS 	[Bank State],
                        '' AS 	[Bank PostCode],	
                        '' AS 	[Bank Account Name],
                        '' AS [Bank Account Number],
                        '' AS 	[IFSC CODE],
                        '' AS 	[MICR CODE],
                        '' AS [Bank Account Type],
                        '' AS 	[Bank Branch Name],
                        '' AS 	[Currency],
                        '' AS 	[Swift Code],
                        'True' AS 	[POA Avaliable],	
                        '' AS 	[Second Holder Name],
                        '' AS 	[Third Holder Name],
                        '' AS 	[Fixed Income],
                        'True' AS 	[Equity],
                        'True' AS 	[Mutual Fund],
                        '' AS 	[IPO],
                        '' AS 	[Derivative],
                        '' AS 	[Others],	
                        '' AS 	[Fee Template Name],
                        '' AS 	[Fee Template Type],	
                        '' AS 	[Fee Template Percentage],
                        '' AS 	[Fixed Fee Frequency],
                        '' AS 	[Performance Fee Frequency],
                        '' AS 	[Performance Fee Sharing Percentage],
                        '' AS 	[Performance Fee Hurdle Rate],
                        '' AS 	[Applied From Date],
                        '' AS 	[Applied To Date],
                        '' AS 	[Approved By],
                        'Email' AS 	[Send Portfolio Report By],	
                        'Email' AS 	[Send Alert By],	
                        '' AS 	[Send To],
                        '' as	[Accept Order Request],	
                        '' AS 	[Financial Month Start From],
                        E.DP_NAME  AS 	[Custodian Name],	
                        ''''+E.DP_ID +E.accountNo  AS 	[Custody Account Number],
                        CASE WHEN LEFT(E.DP_ID,2) = 'IN'  THEN 'NSDL' 
                            ELSE 'CDSL' END  AS 	[Dp Type],	
                        'Single' AS 	[Mode Of Holding],	
                        '' AS 	[Custodian Second Holder Name],	
                        '' AS 	[Custodian Third Holder Name],
                        '' AS 	[Custodian Second Holder PAN],
                        '' AS 	[Custodian Third Holder PAN],
                        '' AS 	[Custodian Second Holder Phone],	
                        '' AS 	[Custodian Third Holder Phone],	
                        '' AS 	[Custodian Second Holder Email],	
                        '' AS 	[Custodian Third Holder Email],	
                        A.Backofficecodeequity AS 	[MF UCC Demat],
                        '' AS 	[MF UCC Physical],
                        isnull(F.Nomineename,'') AS [Nominee Name],
                        CASE 
                            WHEN F.IsMinor1 = '0'  THEN 'False' 
                            WHEN F.IsMinor1 = '1'  THEN 'True' 
                            ELSE 'False' END  AS [Nominee Is Minor],	
                        isnull(F.NomineeDOM,'') AS 	[Nominee DOB], 
                        isnull(F.Nomineerelation,'') AS [Nominee Relationship],
                        isnull(F.NomShare1,'0') AS 	[Nominee Share Percentage],
                        '' AS 	[Nominee Number],
                        isnull(F.GuardianName1,'')  AS 	[Nominee Guardian Name],
                        isnull(F.GuardianPAN1,'') AS 	[Nominee Guardian PAN],
                        isnull(F.GuardianAddress1,'') AS 	[Nominee Guardian Address],	
                        '' AS 	[Nominee TPA Name],
                        isnull(G.Manager_Name,'') AS 	[RM Name],
                        isnull(G.Mobile_No,'') AS 	[RM User Id],
                        isnull(G.AssociatedNature,'') AS [RM Type],
                        'HO' AS 	[RM Branch],	
                        'PMS' AS 	[RM Business Unit],
                        isnull(G.Reporting_To,'') AS 	[RM Introducer],
                        '' AS 	[RM Consultant],
                        '' as [CLOSE DATE] 
                        -- RANK () OVER (PARTITION BY A.pan_no ORDER BY A.client_code desc ) AS Rank_no 
                        from HDR_CLIENT A	
                        INNER JOIN HDR_SCHEME B on A.SchemeCode = B.SchemeCode
                        Left JOIN Dtl_CommonBank C  ON  A.defaultBankac = C.AccountCode   
                        Left JOIN HDR_CommonBank D ON D.Bankcode = C.BankCode
                        INNER JOIN HDR_DPMast E ON A.client_code = E.client_code 
                        INNER JOIN hdr_Clienthead F ON A.head_clientcode = F.Client_code
                        LEFT join Hdr_Manager G on a.rmcode = g.manager_code 
                        WHERE A.SubBrokerCode IS NOT NULL AND A.SCHEMECODE IN(15,16)
                        and A.ACTIVEDATE >= '{from_date}' 
                        AND E.DefaultAC = 'Y'
                    """)
    portfolio_df = pl.read_database(portfolio_sql, db)
    
    client_bank_nri_sql = text(f"""
                                Select 
                                A.pan_no as [ClientCode], 
                                A.ClientName AS [Name], 
                                I.ADDRESS1 as [AddressLine1],	
                                I.ADDRESS2 as [AddressLine2],	
                                I.City as [City],	
                                'Maharashtra' as [State],	
                                I.Pin as [PostCode],	
                                I.BankMainName as [AccountName],  
                                ''''+ J.BANKACCOUNTNO as [AccountNumber],  
                                'HDFC000060' as [IFSC],	
                                '' as [MICR],	
                                '' as [SwiftCode],	
                                'Saving' as BankAccountType,	
                                'Individual' as [AccountLink],	
                                I.BRANCHNAME as [BranchName],	
                                'Rupee' as [Currency],	
                                A.ACTIVEDATE AS FromDate,	
                                '' AS SecondHolderName,	
                                '' AS ThirdHolderName,	
                                J.Account_Status AS AccountStatus,	
                                J.AccountName as ForeignBankDetails,	
                                '' AS BankAccountCategory,	
                                '' AS [Order] 
                                from HDR_Client A
                                INNER JOIN hdr_clientHEAD F ON a.head_clientcode = F.Client_code
                                INNER join HDR_Scheme D on A.SchemeCode=D.SchemeCode  
                                INNER JOIN Dtl_CommonBank H  ON A.client_code = H.ClientCode   
                                LEFT JOIN [HDR_Bankmaster] I ON H.Bankcode = I.BankCode
                                LEFT JOIN HDR_Account J  ON H.AccountCode = J.AccountCode 
                                where 
                                A.SchemeCode IN (15,16) AND 
                                a.SubBrokerCode IS NOT NULL and 
                                A.poolaccount = 0 and 
                                A.ACTIVEDATE >='{from_date}' 
                            """)
    client_bank_nri_df = pl.read_database(client_bank_nri_sql, db)
    
    client_bank_pool_sql = text(f"""
                            Select 
                            A.BackofficeCodeequity as [ClientCode], 
                            A.BACKOFFICECODEEQUITY AS 	[ClientStrategyCode],	
                            A.ClientName AS [Name], 
                            I.BANKADDRESS1 as [AddressLine1],	
                            I.BANKADDRESS2 as [AddressLine2],	
                            I.City as [City],	
                            'Maharashtra' as [State],	
                            I.Pin as [PostCode],	
                            I.BANKNAME as [AccountName],  
                            ''''+ I.BANKACCOUNTNO as [AccountNumber],  
                            I.Email as [IFSC],	
                            I.FAX as [MICR],	
                            '' as [SwiftCode],	
                            I.BankAccountType,	
                            'Pool' as [AccountLink],	
                            I.BANKBRANCH as [BranchName],	
                            'Rupee' as [Currency],	
                            A.ACTIVEDATE AS FromDate,	
                            '' AS SecondHolderName,	
                            '' AS ThirdHolderName,	
                            'Active' AS AccountStatus,	
                            J.AccountName as ForeignBankDetails,	
                            '' AS BankAccountCategory,	
                            '' AS [Order] 
                            from HDR_Client A
                            INNER JOIN hdr_clientHEAD F ON a.head_clientcode = F.Client_code
                            Left join HDR_Scheme D on A.SchemeCode=D.SchemeCode  
                            INNER JOIN Dtl_CommonBank H  ON A.defaultBankac = H.AccountCode   
                            INNER JOIN HDR_CommonBank I ON H.Bankcode = I.BankCode
                            INNER JOIN HDR_Account J  ON H.AccountCode = J.AccountCode 
                            where 
                            A.SchemeCode IN (15,16) AND 
                            a.SubBrokerCode IS NOT NULL and 
                            A.poolaccount = 1 and 
                            A.ActiveDate > '{from_date}' 
                            ORDER BY [ClientCode]
                        """)
    client_bank_pool_df = pl.read_database(client_bank_pool_sql, db)

    capital_reg_sql = text(f"""
                    select c.BACKOFFICECODEEQUITY as [ClientStrategyCode], 
                    C.ClientName  as [ClientName], 
                    D.StancyCode AS [StrategyCode], 
                    D.SchemeName  as [StrategyName], 
                    D.SchemeName  AS [ModelName], 
                    voucherdate AS [TransactionDate], 
                    CASE 
                        WHEN DrCr = 'C' THEN 'Receipt' 
                        when DrCr = 'D' THEN 'Payment' 
                        ELSE '' END as [TransactionType],
                    abs(Amount) AS AMOUNT, 
                    Narration AS Remarks,  
                    C.pan_no as [ClientCode],
                    '' AS "Check"
                    from trn_ledger A inner join hdr_account B on A.accountcode = B.accountcode 
                    INNER JOIN HDR_CLIENT c ON c.cLIENT_CODE = a.ClientCode
                    INNER JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                    Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode  
                    where C.SchemeCode in(16,15) 
                    and a.accountcode = 264 --AND [SOURCE] NOT IN  ('EJ','WM','MJ','WJ','JV')
                    and voucherdate between '{from_date}' and '{to_date}' 
                    order by a.clientcode, voucherdate
                """)
    capital_reg_df = pl.read_database(capital_reg_sql, db)

    corpus_dividend_sql = text(f"""
                                select c.BACKOFFICECODEEQUITY as [Client Code], 
                                C.ClientName  as [Client Name], 
                                D.StancyCode AS [Strategy Code], 
                                D.SchemeName  as [Strategy Name], 
                                D.SchemeName  AS [Model Name], 
                                voucherdate AS [Transaction Date], 
                                CASE 
                                WHEN DrCr = 'C' THEN 'Receipt' 
                                when DrCr = 'D' THEN 'Payment' 
                                ELSE '' END as [Transaction Type],
                                a.accountcode, 
                                F.AccountName, 
                                [SOURCE],
                                abs(Amount) AS AMOUNT, 
                                Narration AS Remarks,  
                                C.pan_no as [AP Code], 
                                a.TransactionNo
                                from trn_ledger A inner join hdr_account B on A.accountcode = B.accountcode 
                                INNER JOIN HDR_CLIENT c ON c.cLIENT_CODE = a.ClientCode
                                INNER JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                                Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode  
                                INNER JOIN HDR_Account F ON F.AccountCode = A.AccountCode
                                where a.transactionno  in (
                                select  a.TransactionNo 
                                from trn_ledger A inner join hdr_account B on A.accountcode = B.accountcode 
                                INNER JOIN HDR_CLIENT c ON c.cLIENT_CODE = a.ClientCode
                                Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode  
                                where C.SchemeCode in(16,15) and a.accountcode in (264,9953) ) and C.SchemeCode in(16,15) 
                                and voucherdate between '{from_date}'  and '{to_date}' 
                                order by TransactionNo, a.accountcode
                            """)
    corpus_dividend_df = pl.read_database(corpus_dividend_sql, db)

    transaction_equity_sql = text(f"""
                                select 
                                c.BACKOFFICECODEEQUITY as ClientStrategyCode, 
                                c.CLIENTNAME as "Client Name", 
                                D.StancyCode AS StrategyCode, 
                                D.SchemeName  as StrategyName, 
                                D.SchemeName  AS ModelName, 
                                bill_date AS TransactionDate,
                                cont_date As SettlementDate,
                                case a.bill_no
                                    when 'OPENING' then 'Security In'
                                    when 'WITHDRAWAL' then 'Security Out'
                                    else (case a.tran_type when 'B' then 'Buy' else 'Sell' end)
                                    end as TransactionType,
                                a.mark_rate as MarketRate,
                                a.deliv_qty as Quantity,
                                (a.mark_rate * a.deliv_qty) as TransactionAmount,
                                abs(a.mark_rate - a.tran_rate) BrokeragePerUnit,
                                ISNULL((a.ServTaxChg + a.dtlbill_ServiceTax),0) as ServiceTax,
                                a.stt as SttAmount,
                                ISNULL(turntaxchg,0) as TurnTax,
                                a.otherchg as OtherTax,
                                Ex.nsesymb as Symbol,
                                Ex.fullname as SecurityName,
                                Ex.ISINDemat as Isin,
                                Case a.exch 
                                    when 1 then 'BSE'
                                    when 2 then 'NSE'
                                    when 3 then 'OTH'
                                    when 4 then 'SOM'
                                    when 5 then 'SH'
                                    when 6 then 'EX'
                                    Else 'DIR'
                                End As Exchange,
                                'Shares - Listed' as SecurityType,
                                '' as MFFolio, 
                                C.PAN_NO as ClientCode,
                                isnull(acq_date, bill_date) as AcquisitionDate, 
                                acq_rate as AcquisitionPrice
                                from dtl_bill  A  INNER JOIN HDR_CLIENT c ON c.CLIENT_CODE = a.Client_code
                                Left JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                                Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode
                                Left Join Exchonline Ex on Ex.Scrip_key=a.Scrip_code
                                where 
                                a.bill_no NOT LIKE 'BONUS%' 
                                AND a.bill_no NOT LIKE 'DMERG%' 
                                AND a.bill_no NOT LIKE 'MERG%' 
                                AND a.bill_no NOT LIKE 'SPLIT%'
                                and  C.SchemeCode in(15,16)
                                and bill_date between '{from_date}' and '{to_date}'  
                                order by a.client_code, bill_date
                            """)
    transaction_equity_df = pl.read_database(transaction_equity_sql, db)

    transaction_mf_sql = text(f"""
                                select 
                                c.BACKOFFICECODEEQUITY as ClientStrategyCode, 
                                c.CLIENTNAME as "Client Name", 
                                D.StancyCode AS StrategyCode, 
                                D.SchemeName  as StrategyName, 
                                D.SchemeName  AS ModelName, 
                                bill_date AS TransactionDate,
                                cont_date As SettlementDate,
                                case a.bill_no
                                    when 'OPENING' then 'Security In'
                                    when 'WITHDRAWAL' then 'Security Out'
                                    else (case a.tran_type when 'B' then 'Buy' else 'Sell' end)
                                    end as TransactionType,
                                a.mark_rate as MarketRate,
                                a.deliv_qty as Quantity,
                                (a.mark_rate * a.deliv_qty) as TransactionAmount,
                                abs(a.mark_rate - a.tran_rate) BrokeragePerUnit,
                                ISNULL((a.ServTaxChg + a.dtlbill_ServiceTax),0) as ServiceTax,
                                a.stt as SttAmount,
                                ISNULL(turntaxchg,0) as TurnTax,
                                a.otherchg as OtherTax,
                                Ex.nsesymb as Symbol,
                                Ex.fullname as SecurityName,
                                Ex.ISINDemat as Isin,
                                Case a.exch 
                                    when 1 then 'BSE'
                                    when 2 then 'NSE'
                                    when 3 then 'OTH'
                                    when 4 then 'SOM'
                                    when 5 then 'SH'
                                    when 6 then 'EX'
                                    Else 'DIR'
                                    End As Exchange,
                                'Shares - Listed' as SecurityType,
                                '' as MFFolio, 
                                C.PAN_NO as ClientCode,
                                isnull(acq_date, bill_date) as AcquisitionDate, 
                                acq_rate as AcquisitionPrice
                                from dtl_bill  A  INNER JOIN HDR_CLIENT c ON c.CLIENT_CODE = a.Client_code
                                Left JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                                Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode
                                Left Join Exchonline Ex on Ex.Scrip_key=a.Scrip_code
                                where 
                                a.bill_no NOT LIKE 'BONUS%' 
                                AND a.bill_no NOT LIKE 'DMERG%' 
                                AND a.bill_no NOT LIKE 'MERG%' 
                                AND a.bill_no NOT LIKE 'SPLIT%'
                                and  C.SchemeCode in(15,16)
                                and bill_date between '{from_date}' and '{to_date}'  
                                order by a.client_code, bill_date
                            """)
    transaction_mf_df = pl.read_database(transaction_mf_sql, db)

    ledger_extract_sql = text(f"""
                            SELECT D.BACKOFFICECODEEQUITY as "ClientStrategyCode",
                            D.ClientName    as "ClientName", 
                            E.StancyCode AS "StrategyCode", 
                            E.SchemeName  as "StrategyName", 
                            E.SchemeName  AS "ModelName", 
                            voucherdate AS "TransactionDate", 
                            DrCr as "TransactionType",
                            A.[SOURCE] as "A_SOURCE", 
                            B.GROUPCODE as "B_GROUPCODE",C.ACCOUNTNAME as "C_ACCOUNTNAME", 
                            B.ACCOUNTCODE as B_ACCOUNTCODE,B.ACCOUNTNAME as "B_ACCOUNTNAME", 
                            abs(A.Amount) as A_Amount,
                            A.Narration as A_Narration, TransactionNo as A_TransactionNo, d.pan_no as Clientcode, A.*  
                            FROM TRN_LEDGER A INNER JOIN 
                            HDR_ACCOUNT B ON A.ACCOUNTCODE = B.ACCOUNTCODE INNER JOIN 
                            HDR_ACCOUNT C ON B.GROUPCODE = C.ACCOUNTCODE INNER JOIN 
                            HDR_CLIENT D ON D.CLIENT_CODE = A.CLIENTCODE 
                            Left join HDR_Scheme E on D.SchemeCode = E.SchemeCode  
                            Left JOIN HDR_ClientHead F ON D.head_clientcode = F.Client_code
                            where D.SchemeCode in(16,15) and voucherdate between '{from_date}' and '{to_date}' 
                            order by voucherdate
                            """)
    ledger_extract_df = pl.read_database(ledger_extract_sql, db)

    bank_book_detail_sql = text(f"""
                            select c.BACKOFFICECODEEQUITY as "Client Code", 
                            C.ClientName  as "Client Name", 
                            D.StancyCode AS "StrategyCode", 
                            D.SchemeName  as "StrategyName", 
                            D.SchemeName  AS "ModelName", 
                            A.DrCr as DebitCredit, 
                            voucherdate AS  "TransactionDate", 
                            CASE
                                WHEN DrCr= 'C' THEN 'Receipt' 
                                WHEN DrCr= 'D' THEN 'Payment' 
                                END AS "Transaction Type", 
                            B.AccountName AS TransactionSubType,
                            abs(Amount) AS AMOUNT, 
                            Narration AS Remarks,  
                            C.pan_no as "AP Code", 
                            '''' +b.BANKACCOUNTNO AS BANKACCOUNTNO ,
                            A.TransactionNo

                            from trn_ledger A inner join hdr_account B on A.accountcode = B.accountcode 
                            INNER JOIN HDR_CLIENT c ON c.cLIENT_CODE = a.ClientCode
                            INNER JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                            Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode  
                            where D.SchemeCode in(16,15) and [SOURCE]  IN  ('RP','PY') and voucherdate BETWEEN '{from_date}' AND '{to_date}' 
                            order by a.clientcode, voucherdate 
                            """)
    bank_book_detail_df = pl.read_database(bank_book_detail_sql, db)

    bank_book_records_sql = text(f"""
                            select c.BACKOFFICECODEEQUITY as "Client Code", 
                            C.ClientName  as "Client Name", 
                            D.StancyCode AS "StrategyCode", 
                            D.SchemeName  as "StrategyName", 
                            D.SchemeName  AS "ModelName", 
                            A.DrCr as DebitCredit, 
                            voucherdate AS  "TransactionDate", 
                            CASE
                                WHEN DrCr= 'C' THEN 'Receipt' 
                                WHEN DrCr= 'D' THEN 'Payment' 
                                END AS "Transaction Type", 
                            B.AccountName AS TransactionSubType,
                            abs(Amount) AS AMOUNT, 
                            Narration AS Remarks,  
                            C.pan_no as "AP Code", 
                            '''' +b.BANKACCOUNTNO AS BANKACCOUNTNO ,
                            A.TransactionNo

                            from trn_ledger A inner join hdr_account B on A.accountcode = B.accountcode 
                            INNER JOIN HDR_CLIENT c ON c.cLIENT_CODE = a.ClientCode
                            INNER JOIN HDR_ClientHead E ON C.head_clientcode = E.Client_code
                            Left join HDR_Scheme D on C.SchemeCode=D.SchemeCode  
                            where D.SchemeCode in(16,15) and [SOURCE]  IN  ('RP','PY') and voucherdate BETWEEN '{from_date}' AND '{to_date}' 
                            order by a.clientcode, voucherdate 
                            """)
    bank_book_records_df = pl.read_database(bank_book_records_sql, db)

    divident_dump_sql = text(f"""
                                select backofficecodeequity as "A_backofficecodeequity", 
                                A.CLIENTNAME as "A_Client Name", 
                                D.ISINDEMAT as "D_ISINDEMAT", D.fullname as "D_fullname", D.nsesymb as "D_nsesymb", 
                                D.bsecode as "D_bsecode", B.Quantity as "B_Qty", C.Date as "C_date", E.DivQty as "E_DivQty",
                                E.VOUCHERDATE AS "E_RECEIVEDDATE", B.DividendToBeReceived as "B_DividendToBeReceived", 
                                B.dividendreceived as "B_dividendreceived", E.DivAmount as "E_DivAmount", E.TDSAmount as "E_TDSAmount", 
                                B.EntryNo as "BB_EntryNo", B.Tranno as "BB_Tranno", B.ClientCode as "BB_ClientCode", 
								B.Backofficecode as "BB_Backofficecode", B.Quantity as "BB_Quantity", 
								B.DividendToBeReceived as "BB_DividendToBeReceived", B.dividendreceived as "BB_dividendreceived", 
								B.cusipid as "BB_cusipid", B.exchrate as "BB_exchrate", B.baseamount as "BB_baseamount"
								,C.*
                                from hdr_client A inner join 
                                hdr_clientequitydividend B on A.client_code = B.ClientCode inner join 
                                HDR_EquityDividend C ON C.TRANNO = B.Tranno LEFT JOIN 
                                Exchonline D ON C.ScripCode = D.commonscripcode LEFT JOIN 
                                dtl_equitydividendreceived E ON E.LogicalDivEntryNo = B.EntryNo  
                                Left join HDR_Scheme F on A.SchemeCode=F.SchemeCode  
                                where A.SchemeCode in(16,15) and E.VOUCHERDATE >= '{from_date}' 
                                order by C.DATE
                            """)
    divident_dump_df = pl.read_database(divident_dump_sql, db)

    portfolio_ids1_sql = text(f"exec pms_clientreport_detailedstock;1 '0','{from_date}','L','SA'")
    
    portfolio_ids2_sql = text(f"""
                                exec sp_pms_dsp_ClientReport_InvestmentDistributionWithTBC;1 '0','{to_date}','L','pms            ',15,0,'S',0
                            """)
    
    portfolio_ids3_sql = text(f"""
                                select backofficecodeequity, clientname, client_code, schemecode,activedate, active from HDR_Client where schemecode in (15,16) 
                            """)
    
    portfolio_ids4_sql = text(f"select isindemat, scrip_key, nsesymb, bsecode, fullname, bse_cloprice, nse_currprice from exchonline")
    
    portfolio_ids1_df = pl.read_database(portfolio_ids1_sql, db).to_pandas()
    portfolio_ids2_df = pl.read_database(portfolio_ids2_sql, db).to_pandas()
    portfolio_ids3_df = pl.read_database(portfolio_ids3_sql, db).to_pandas()
    portfolio_ids4_df = pl.read_database(portfolio_ids4_sql, db).to_pandas()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        portfolio_ids1_df.to_excel(writer, sheet_name='Portfolio Detail', index=False)
        portfolio_ids2_df.to_excel(writer, sheet_name='Portfolio Summary', index=False)
        portfolio_ids3_df.to_excel(writer, sheet_name='HDR Client', index=False)
        portfolio_ids4_df.to_excel(writer, sheet_name='Exchonline', index=False)
    output.seek(0)

    # print(daily_client_nav_df.head())
    # print(client_master_df.head())
    cutodian_files.extend(
                            [
                                create_excel(daily_client_nav_df, f"Daily Client NAV {date_str}.xls"),
                                create_excel(client_master_df, f"Client Master {date_str}.xls"),
                                create_excel(portfolio_df, f"Portfolio {date_str}.xls"),
                                create_excel(client_bank_nri_df, f"Client Bank NRI {date_str}.xls"),
                                create_excel(client_bank_pool_df, f"Client Bank POOL {date_str}.xls"),
                                create_excel(capital_reg_df, f"Capital Register {date_str}.xls"),
                                create_excel(corpus_dividend_df, f"Corpus Dividend Out {date_str}.xls"),
                                create_excel(transaction_equity_df, f"Transaction Equity {date_str}.xls"),
                                create_excel(transaction_mf_df, f"Transaction MF {date_str}.xls"),
                                create_excel(ledger_extract_df, f"Ledger Extract {date_str}.xls"),
                                create_excel(bank_book_detail_df, f"Bank Book Detail {date_str}.xls"),
                                create_excel(bank_book_records_df, f"Bank Book Records {date_str}.xls"),
                                create_excel(divident_dump_df, f"Divident Dump {date_str}.xls"),
                                (f"Portfolio Hold IDS {date_str}.xlsx", output),
                            ]
    )

    # Create a zip file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for filename, buffer in cutodian_files:
            zip_file.writestr(filename, buffer.getvalue())
    
    # Seek to the beginning of the buffer to ensure it is read from the start
    zip_buffer.seek(0)

    return StreamingResponse(zip_buffer, media_type="application/zip",
                             headers={"Content-Disposition": f'attachment; filename="Alpha Fund Acc {date_str}.zip"'})

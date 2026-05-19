import json


MOCK_GUIDEWIRE_POLICY_RESPONSE = json.loads(
    """
    {
      "BaseState": "CA",
      "PolicyNumber": "6172668164",
      "PreferredCoverageCurrency": "usd",
      "PreferredSettlementCurrency": "usd",
      "PrimaryInsuredName": "Exavalu Test",
      "UWCompany": {
        "Code": "1111_11111"
      },
      "BusinessAutoLine": {
        "Fleet": "NonFleet",
        "NumAddInsured": 0,
        "Drivers": [
          {
            "FirstName": "Second",
            "LastName": "Driver",
            "DateOfBirth": "2000-12-10T00:00:00+05:30",
            "LicenseNumber": "C121098",
            "LicenseState": "CA",
            "SeqNumber": 2,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "First",
            "LastName": "Driver",
            "DateOfBirth": "2000-12-10T00:00:00+05:30",
            "LicenseNumber": "F1212345",
            "LicenseState": "CA",
            "SeqNumber": 1,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Michael",
            "LastName": "Johnson",
            "DateOfBirth": "1988-04-15T00:00:00+05:30",
            "LicenseNumber": "MJ458921",
            "LicenseState": "CA",
            "SeqNumber": 3,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Sarah",
            "LastName": "Williams",
            "DateOfBirth": "1992-09-21T00:00:00+05:30",
            "LicenseNumber": "SW774512",
            "LicenseState": "NV",
            "SeqNumber": 4,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "David",
            "LastName": "Brown",
            "DateOfBirth": "1985-07-10T00:00:00+05:30",
            "LicenseNumber": "DB902341",
            "LicenseState": "AZ",
            "SeqNumber": 5,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Emily",
            "LastName": "Davis",
            "DateOfBirth": "1995-01-18T00:00:00+05:30",
            "LicenseNumber": "ED334455",
            "LicenseState": "CA",
            "SeqNumber": 6,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Robert",
            "LastName": "Miller",
            "DateOfBirth": "1979-11-03T00:00:00+05:30",
            "LicenseNumber": "RM667788",
            "LicenseState": "TX",
            "SeqNumber": 7,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Jessica",
            "LastName": "Taylor",
            "DateOfBirth": "1990-06-25T00:00:00+05:30",
            "LicenseNumber": "JT998877",
            "LicenseState": "CA",
            "SeqNumber": 8,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Mel",
            "LastName": "Lowell",
            "DateOfBirth": "1947-04-23T00:00:00+05:30",
            "LicenseNumber": "L400552471430",
            "LicenseState": "FL",
            "SeqNumber": 9,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Barry",
            "LastName": "Tepper",
            "DateOfBirth": "1956-11-06T00:00:00+05:30",
            "LicenseNumber": "T160060564060",
            "LicenseState": "FL",
            "SeqNumber": 10,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "David",
            "LastName": "Trell",
            "DateOfBirth": "1964-02-15T00:00:00+05:30",
            "LicenseNumber": "T640162640550",
            "LicenseState": "FL",
            "SeqNumber": 11,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Christopher",
            "LastName": "L. Morris",
            "DateOfBirth": "1986-12-20T00:00:00+05:30",
            "LicenseNumber": "M620112864600",
            "LicenseState": "FL",
            "SeqNumber": 12,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Thomas",
            "LastName": "Forlenza",
            "DateOfBirth": "1965-01-27T00:00:00+05:30",
            "LicenseNumber": "F645830650270",
            "LicenseState": "FL",
            "SeqNumber": 13,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          },
          {
            "FirstName": "Unus",
            "LastName": "Samad",
            "DateOfBirth": "1976-02-29T00:00:00+05:30",
            "LicenseNumber": "S530840760690",
            "LicenseState": "FL",
            "SeqNumber": 14,
            "EffectiveDate": "2024-01-06T00:01:00+05:30",
            "ExpirationDate": "2025-01-06T00:01:00+05:30"
          }
        ],
        "Vehicles": [
          {
            "VehicleNumber": 1,
            "Year": 2004,
            "Make": "Mazda",
            "Model": "MPV",
            "Vin": "1GCHK23193F138392",
            "VehicleType": "Commercial",
            "VehicleClassCode": "005603",
            "VehicleRadius": "LessThan50Miles",
            "VehicleSizeClass": "HeavyTruckTractor",
            "PrimaryUse": "Service",
            "Industry": "Truckers",
            "IndustryUse": "contractother",
            "LeaseOrRent": false,
            "VehicleCondition": true,
            "CostNew": "15000.00 usd",
            "Location": {
              "LocationNum": 1
            },
            "Coverages": [
              {
                "Pattern": "BAComprehensiveCov",
                "CovTerms": [
                  {
                    "PatternCode": "BAComprehensiveDdct",
                    "DisplayValue": "1,000",
                    "ValueTypeName": "Option",
                    "ValueAsString": "1000"
                  },
                  {
                    "PatternCode": "BAZeroGlass",
                    "DisplayValue": "No",
                    "ValueTypeName": "bit",
                    "ValueAsString": "false"
                  }
                ]
              },
              {
                "Pattern": "BACollisionCov",
                "CovTerms": [
                  {
                    "PatternCode": "BACollisionDeduct",
                    "DisplayValue": "500",
                    "ValueTypeName": "Option",
                    "ValueAsString": "500"
                  }
                ]
              }
            ]
          },
          {
            "VehicleNumber": 2,
            "Year": 2002,
            "Make": "Toyota",
            "Model": "Corolla",
            "Vin": "1FMRU15W33LA95540",
            "VehicleType": "PP",
            "VehicleClassCode": "0426",
            "LeaseOrRent": false,
            "VehicleCondition": true,
            "CostNew": "12000.00 usd",
            "Location": {
              "LocationNum": 1
            },
            "Coverages": [
              {
                "Pattern": "BAComprehensiveCov",
                "CovTerms": [
                  {
                    "PatternCode": "BAComprehensiveDdct",
                    "DisplayValue": "1,000",
                    "ValueTypeName": "Option",
                    "ValueAsString": "1000"
                  },
                  {
                    "PatternCode": "BAZeroGlass",
                    "DisplayValue": "No",
                    "ValueTypeName": "bit",
                    "ValueAsString": "false"
                  }
                ]
              },
              {
                "Pattern": "BACollisionCov",
                "CovTerms": [
                  {
                    "PatternCode": "BACollisionDeduct",
                    "DisplayValue": "No Deductible",
                    "ValueTypeName": "Option",
                    "ValueAsString": "0"
                  }
                ]
              }
            ]
          }
        ],
        "BALineCoverages": [
          {
            "Pattern": "BAOwnedLiabilityCov",
            "CovTerms": [
              {
                "PatternCode": "BAOwnedLiabilityLimit",
                "DisplayValue": "1M CSL",
                "ValueTypeName": "Package",
                "ValueAsString": "1M"
              }
            ]
          }
        ],
        "BAModifiers": [
          {
            "PatternCode": "LiabScheduleCredits",
            "Eligible": true,
            "RateModifier": "0.0000",
            "State": "CA",
            "ValueFinal": true,
            "RateFactors": [
              {
                "RateFactorType": "Employees",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "SafetyOrganization",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "Management",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "SafetyEquipment",
                "Assessment": "0.0000"
              }
            ]
          },
          {
            "PatternCode": "PropScheduleCredits",
            "Eligible": true,
            "RateModifier": "0.0000",
            "State": "CA",
            "ValueFinal": true,
            "RateFactors": [
              {
                "RateFactorType": "ValuesInsured",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "SafetyEquipment",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "SafetyOrganization",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "Management",
                "Assessment": "0.0000"
              },
              {
                "RateFactorType": "Employees",
                "Assessment": "0.0000"
              }
            ]
          }
        ],
        "Jurisdictions": [
          {
            "State": "CA",
            "Coverages": [
              {
                "Pattern": "BAOwnedUMBICov",
                "CovTerms": [
                  {
                    "PatternCode": "BAOwnedUMBI",
                    "DisplayValue": "25/50",
                    "ValueTypeName": "Package",
                    "ValueAsString": "25/50"
                  }
                ]
              },
              {
                "Pattern": "BAOwnedUMPDCov",
                "CovTerms": [
                  {
                    "PatternCode": "BAUMPDLimit",
                    "DisplayValue": "3,500",
                    "ValueTypeName": "Option",
                    "ValueAsString": "3500"
                  }
                ]
              }
            ]
          }
        ]
      },
      "PeriodAnswers": [
        {
          "QuestionCode": "AgentInspected",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "AgentInspectionDate"
        },
        {
          "QuestionCode": "AlteredVehicles",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "AnyUnownedVehicles",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "Asbestos",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "BusinessHours"
        },
        {
          "QuestionCode": "DriverRecruiting",
          "BooleanAnswer": true
        },
        {
          "QuestionCode": "EmployeeAutoUsage",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "FamilyMemberUsage",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "HazMat",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "HoldHarmless",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "LeasedVehicles",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "MVRVerifications",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "MovingViolations",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "OtherFilings",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "OwnLargeVehicles",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "OwnVehicles",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "OwnedNotScheduled",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "SprayPrune",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "VehicleMaintProgram",
          "BooleanAnswer": false
        },
        {
          "QuestionCode": "WorkersCompCoverages",
          "BooleanAnswer": false
        }
      ],
      "PolicyLocations": [
        {
          "LocationNum": 1,
          "AccountLocation": {
            "AddressLine1": "2134 Parkway",
            "City": "Pigeon Forge",
            "State": "CA",
            "PostalCode": "37863-2995",
            "Country": "US",
            "LocationNum": 1
          },
          "TerritoryCodes": [
            {
              "Code": "32"
            }
          ]
        }
      ],
      "PrimaryNamedInsured": {
        "FirstName": "Exavalu",
        "LastName": "Test",
        "PublicID": "pc:8803",
        "Subtype": "Person",
        "PrimaryAddress": {
          "AddressLine1": "2134 Parkway",
          "AddressType": "other",
          "City": "Pigeon Forge",
          "State": "CA",
          "PostalCode": "37863-2995",
          "Country": "US"
        }
      }
    }
    """
)

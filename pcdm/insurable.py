from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.party import Household, InsurableObject


class Vehicle(Base):
    __tablename__ = "vehicle"

    vehicle_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    vehicle_model_year: Mapped[int | None] = mapped_column(Integer)

    vehicle_model_name: Mapped[str | None] = mapped_column(String)

    vehicle_driving_wheel_quantity: Mapped[int | None] = mapped_column(Integer)

    vehicle_make_name: Mapped[str | None] = mapped_column(String)

    vehicle_identification_number: Mapped[str | None] = mapped_column(String)

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="Vehicle.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="vehicle",
    )

    automobile: Mapped[list[Automobile]] = relationship(
        "Automobile",
        primaryjoin="Vehicle.vehicle_id == Automobile.vehicle_id",
        back_populates="vehicle",
    )

    van: Mapped[list[Van]] = relationship(
        "Van", primaryjoin="Vehicle.vehicle_id == Van.vehicle_id", back_populates="vehicle"
    )

    motorcycle: Mapped[list[Motorcycle]] = relationship(
        "Motorcycle",
        primaryjoin="Vehicle.vehicle_id == Motorcycle.vehicle_id",
        back_populates="vehicle",
    )

    recreational_vehicle: Mapped[list[RecreationalVehicle]] = relationship(
        "RecreationalVehicle",
        primaryjoin="Vehicle.vehicle_id == RecreationalVehicle.vehicle_id",
        back_populates="vehicle",
    )

    construction_vehicle: Mapped[list[ConstructionVehicle]] = relationship(
        "ConstructionVehicle",
        primaryjoin="Vehicle.vehicle_id == ConstructionVehicle.vehicle_id",
        back_populates="vehicle",
    )

    watercraft: Mapped[list[Watercraft]] = relationship(
        "Watercraft",
        primaryjoin="Vehicle.vehicle_id == Watercraft.vehicle_id",
        back_populates="vehicle",
    )

    boat: Mapped[list[Boat]] = relationship(
        "Boat", primaryjoin="Vehicle.vehicle_id == Boat.vehicle_id", back_populates="vehicle"
    )

    truck: Mapped[list[Truck]] = relationship(
        "Truck", primaryjoin="Vehicle.vehicle_id == Truck.vehicle_id", back_populates="vehicle"
    )

    bus: Mapped[list[Bus]] = relationship(
        "Bus", primaryjoin="Vehicle.vehicle_id == Bus.vehicle_id", back_populates="vehicle"
    )

    trailer: Mapped[list[Trailer]] = relationship(
        "Trailer", primaryjoin="Vehicle.vehicle_id == Trailer.vehicle_id", back_populates="vehicle"
    )

    def __repr__(self) -> str:
        return (
            f"<Vehicle(insurable_object_id='{self.insurable_object_id!s}', "
            f"vehicle_model_year='{self.vehicle_model_year!s}', "
            f"vehicle_model_name='{self.vehicle_model_name!s}', "
            f"vehicle_driving_wheel_quantity='{self.vehicle_driving_wheel_quantity!s}', "
            f"vehicle_make_name='{self.vehicle_make_name!s}', "
            f"vehicle_identification_number='{self.vehicle_identification_number!s}', "
            ")>"
        )


class Automobile(Base):
    __tablename__ = "automobile"

    automobile_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle",
        primaryjoin="Automobile.vehicle_id == Vehicle.vehicle_id",
        back_populates="automobile",
    )

    def __repr__(self) -> str:
        return f"<Automobile(vehicle_id='{self.vehicle_id!s}')>"


class Van(Base):
    __tablename__ = "van"

    van_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", primaryjoin="Van.vehicle_id == Vehicle.vehicle_id", back_populates="van"
    )

    def __repr__(self) -> str:
        return f"<Van(vehicle_id='{self.vehicle_id!s}')>"


class Motorcycle(Base):
    __tablename__ = "motorcycle"

    motorcycle_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle",
        primaryjoin="Motorcycle.vehicle_id == Vehicle.vehicle_id",
        back_populates="motorcycle",
    )

    def __repr__(self) -> str:
        return f"<Motorcycle(vehicle_id='{self.vehicle_id!s}')>"


class RecreationalVehicle(Base):
    __tablename__ = "recreational_vehicle"

    recreational_vehicle_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle",
        primaryjoin="RecreationalVehicle.vehicle_id == Vehicle.vehicle_id",
        back_populates="recreational_vehicle",
    )

    def __repr__(self) -> str:
        return f"<RecreationalVehicle(vehicle_id='{self.vehicle_id!s}')>"


class ConstructionVehicle(Base):
    __tablename__ = "construction_vehicle"

    construction_vehicle_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle",
        primaryjoin="ConstructionVehicle.vehicle_id == Vehicle.vehicle_id",
        back_populates="construction_vehicle",
    )

    def __repr__(self) -> str:
        return f"<ConstructionVehicle(vehicle_id='{self.vehicle_id!s}')>"


class Watercraft(Base):
    __tablename__ = "watercraft"

    watercraft_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle",
        primaryjoin="Watercraft.vehicle_id == Vehicle.vehicle_id",
        back_populates="watercraft",
    )

    def __repr__(self) -> str:
        return f"<Watercraft(vehicle_id='{self.vehicle_id!s}')>"


class Boat(Base):
    __tablename__ = "boat"

    boat_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", primaryjoin="Boat.vehicle_id == Vehicle.vehicle_id", back_populates="boat"
    )

    def __repr__(self) -> str:
        return f"<Boat(vehicle_id='{self.vehicle_id!s}')>"


class Truck(Base):
    __tablename__ = "truck"

    truck_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", primaryjoin="Truck.vehicle_id == Vehicle.vehicle_id", back_populates="truck"
    )

    def __repr__(self) -> str:
        return f"<Truck(vehicle_id='{self.vehicle_id!s}')>"


class Bus(Base):
    __tablename__ = "bus"

    bus_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", primaryjoin="Bus.vehicle_id == Vehicle.vehicle_id", back_populates="bus"
    )

    def __repr__(self) -> str:
        return f"<Bus(vehicle_id='{self.vehicle_id!s}')>"


class Trailer(Base):
    __tablename__ = "trailer"

    trailer_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    vehicle_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("vehicle.vehicle_id"))

    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", primaryjoin="Trailer.vehicle_id == Vehicle.vehicle_id", back_populates="trailer"
    )

    def __repr__(self) -> str:
        return f"<Trailer(vehicle_id='{self.vehicle_id!s}')>"


class ManufacturedObject(Base):
    __tablename__ = "manufactured_object"

    manufactured_object_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="ManufacturedObject.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="manufactured_object",
    )

    def __repr__(self) -> str:
        return f"<ManufacturedObject(insurable_object_id='{self.insurable_object_id!s}')>"


class FarmEquipment(Base):
    __tablename__ = "farm_equipment"

    farm_equipment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="FarmEquipment.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="farm_equipment",
    )

    tractor: Mapped[list[Tractor]] = relationship(
        "Tractor",
        primaryjoin="FarmEquipment.farm_equipment_id == Tractor.farm_equipment_id",
        back_populates="farm_equipment",
    )

    combine: Mapped[list[Combine]] = relationship(
        "Combine",
        primaryjoin="FarmEquipment.farm_equipment_id == Combine.farm_equipment_id",
        back_populates="farm_equipment",
    )

    milking_machine: Mapped[list[MilkingMachine]] = relationship(
        "MilkingMachine",
        primaryjoin="FarmEquipment.farm_equipment_id == MilkingMachine.farm_equipment_id",
        back_populates="farm_equipment",
    )

    def __repr__(self) -> str:
        return f"<FarmEquipment(insurable_object_id='{self.insurable_object_id!s}')>"


class Tractor(Base):
    __tablename__ = "tractor"

    tractor_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    farm_equipment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("farm_equipment.farm_equipment_id")
    )

    farm_equipment: Mapped[FarmEquipment | None] = relationship(
        "FarmEquipment",
        primaryjoin="Tractor.farm_equipment_id == FarmEquipment.farm_equipment_id",
        back_populates="tractor",
    )

    def __repr__(self) -> str:
        return f"<Tractor(farm_equipment_id='{self.farm_equipment_id!s}')>"


class Combine(Base):
    __tablename__ = "combine"

    combine_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    farm_equipment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("farm_equipment.farm_equipment_id")
    )

    farm_equipment: Mapped[FarmEquipment | None] = relationship(
        "FarmEquipment",
        primaryjoin="Combine.farm_equipment_id == FarmEquipment.farm_equipment_id",
        back_populates="combine",
    )

    def __repr__(self) -> str:
        return f"<Combine(farm_equipment_id='{self.farm_equipment_id!s}')>"


class MilkingMachine(Base):
    __tablename__ = "milking_machine"

    milking_machine_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    farm_equipment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("farm_equipment.farm_equipment_id")
    )

    farm_equipment: Mapped[FarmEquipment | None] = relationship(
        "FarmEquipment",
        primaryjoin="MilkingMachine.farm_equipment_id == FarmEquipment.farm_equipment_id",
        back_populates="milking_machine",
    )

    def __repr__(self) -> str:
        return f"<MilkingMachine(farm_equipment_id='{self.farm_equipment_id!s}')>"


class BodyObject(Base):
    __tablename__ = "body_object"

    body_object_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="BodyObject.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="body_object",
    )

    animal: Mapped[list[Animal]] = relationship(
        "Animal",
        primaryjoin="BodyObject.body_object_id == Animal.body_object_id",
        back_populates="body_object",
    )

    def __repr__(self) -> str:
        return f"<BodyObject(insurable_object_id='{self.insurable_object_id!s}')>"


class Animal(Base):
    __tablename__ = "animal"

    animal_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    body_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("body_object.body_object_id")
    )

    body_object: Mapped[BodyObject | None] = relationship(
        "BodyObject",
        primaryjoin="Animal.body_object_id == BodyObject.body_object_id",
        back_populates="animal",
    )

    def __repr__(self) -> str:
        return f"<Animal(body_object_id='{self.body_object_id!s}')>"


class WorkersCompClass(Base):
    __tablename__ = "workers_comp_class"

    workers_comp_class_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="WorkersCompClass.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="workers_comp_class",
    )

    def __repr__(self) -> str:
        return f"<WorkersCompClass(insurable_object_id='{self.insurable_object_id!s}')>"


class Structure(Base):
    __tablename__ = "structure"

    structure_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="Structure.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="structure",
    )

    commercial_structure: Mapped[list[CommercialStructure]] = relationship(
        "CommercialStructure",
        primaryjoin="Structure.structure_id == CommercialStructure.structure_id",
        back_populates="structure",
    )

    combination_structure: Mapped[list[CombinationStructure]] = relationship(
        "CombinationStructure",
        primaryjoin="Structure.structure_id == CombinationStructure.structure_id",
        back_populates="structure",
    )

    residential_structure: Mapped[list[ResidentialStructure]] = relationship(
        "ResidentialStructure",
        primaryjoin="Structure.structure_id == ResidentialStructure.structure_id",
        back_populates="structure",
    )

    def __repr__(self) -> str:
        return f"<Structure(insurable_object_id='{self.insurable_object_id!s}')>"


class CommercialStructure(Base):
    __tablename__ = "commercial_structure"

    commercial_structure_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    structure_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("structure.structure_id"))

    structure: Mapped[Structure | None] = relationship(
        "Structure",
        primaryjoin="CommercialStructure.structure_id == Structure.structure_id",
        back_populates="commercial_structure",
    )

    def __repr__(self) -> str:
        return f"<CommercialStructure(structure_id='{self.structure_id!s}')>"


class CombinationStructure(Base):
    __tablename__ = "combination_structure"

    combination_structure_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    structure_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("structure.structure_id"))

    structure: Mapped[Structure | None] = relationship(
        "Structure",
        primaryjoin="CombinationStructure.structure_id == Structure.structure_id",
        back_populates="combination_structure",
    )

    def __repr__(self) -> str:
        return f"<CombinationStructure(structure_id='{self.structure_id!s}')>"


class ResidentialStructure(Base):
    __tablename__ = "residential_structure"

    residential_structure_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    structure_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("structure.structure_id"))

    structure: Mapped[Structure | None] = relationship(
        "Structure",
        primaryjoin="ResidentialStructure.structure_id == Structure.structure_id",
        back_populates="residential_structure",
    )

    dwelling: Mapped[list[Dwelling]] = relationship(
        "Dwelling",
        primaryjoin="ResidentialStructure.residential_structure_id == Dwelling.residential_structure_id",
        back_populates="residential_structure",
    )

    mobile_home: Mapped[list[MobileHome]] = relationship(
        "MobileHome",
        primaryjoin="ResidentialStructure.residential_structure_id == MobileHome.residential_structure_id",
        back_populates="residential_structure",
    )

    def __repr__(self) -> str:
        return f"<ResidentialStructure(structure_id='{self.structure_id!s}')>"


class Dwelling(Base):
    __tablename__ = "dwelling"

    dwelling_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    residential_structure_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("residential_structure.residential_structure_id")
    )

    residential_structure: Mapped[ResidentialStructure | None] = relationship(
        "ResidentialStructure",
        primaryjoin="Dwelling.residential_structure_id == ResidentialStructure.residential_structure_id",
        back_populates="dwelling",
    )

    def __repr__(self) -> str:
        return f"<Dwelling(residential_structure_id='{self.residential_structure_id!s}')>"


class MobileHome(Base):
    __tablename__ = "mobile_home"

    mobile_home_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    residential_structure_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("residential_structure.residential_structure_id")
    )

    residential_structure: Mapped[ResidentialStructure | None] = relationship(
        "ResidentialStructure",
        primaryjoin="MobileHome.residential_structure_id == ResidentialStructure.residential_structure_id",
        back_populates="mobile_home",
    )

    def __repr__(self) -> str:
        return f"<MobileHome(residential_structure_id='{self.residential_structure_id!s}')>"


class TransportationClass(Base):
    __tablename__ = "transportation_class"

    transportation_class_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="TransportationClass.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="transportation_class",
    )

    scheduled_item: Mapped[list[ScheduledItem]] = relationship(
        "ScheduledItem",
        primaryjoin="TransportationClass.transportation_class_id == ScheduledItem.transportation_class_id",
        back_populates="transportation_class",
    )

    property_in_transit: Mapped[list[PropertyInTransit]] = relationship(
        "PropertyInTransit",
        primaryjoin="TransportationClass.transportation_class_id == PropertyInTransit.transportation_class_id",
        back_populates="transportation_class",
    )

    freight_group: Mapped[list[FreightGroup]] = relationship(
        "FreightGroup",
        primaryjoin="TransportationClass.transportation_class_id == FreightGroup.transportation_class_id",
        back_populates="transportation_class",
    )

    household_content: Mapped[list[HouseholdContent]] = relationship(
        "HouseholdContent",
        primaryjoin="TransportationClass.transportation_class_id == HouseholdContent.transportation_class_id",
        back_populates="transportation_class",
    )

    def __repr__(self) -> str:
        return f"<TransportationClass(insurable_object_id='{self.insurable_object_id!s}')>"


class ScheduledItem(Base):
    __tablename__ = "scheduled_item"

    scheduled_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    transportation_class_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("transportation_class.transportation_class_id")
    )

    transportation_class: Mapped[TransportationClass | None] = relationship(
        "TransportationClass",
        primaryjoin="ScheduledItem.transportation_class_id == TransportationClass.transportation_class_id",
        back_populates="scheduled_item",
    )

    def __repr__(self) -> str:
        return f"<ScheduledItem(transportation_class_id='{self.transportation_class_id!s}')>"


class PropertyInTransit(Base):
    __tablename__ = "property_in_transit"

    property_in_transit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    transportation_class_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("transportation_class.transportation_class_id")
    )

    transportation_class: Mapped[TransportationClass | None] = relationship(
        "TransportationClass",
        primaryjoin="PropertyInTransit.transportation_class_id == TransportationClass.transportation_class_id",
        back_populates="property_in_transit",
    )

    def __repr__(self) -> str:
        return f"<PropertyInTransit(transportation_class_id='{self.transportation_class_id!s}')>"


class FreightGroup(Base):
    __tablename__ = "freight_group"

    freight_group_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    transportation_class_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("transportation_class.transportation_class_id")
    )

    transportation_class: Mapped[TransportationClass | None] = relationship(
        "TransportationClass",
        primaryjoin="FreightGroup.transportation_class_id == TransportationClass.transportation_class_id",
        back_populates="freight_group",
    )

    def __repr__(self) -> str:
        return f"<FreightGroup(transportation_class_id='{self.transportation_class_id!s}')>"


class HouseholdContent(Base):
    __tablename__ = "household_content"

    household_content_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    transportation_class_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("transportation_class.transportation_class_id")
    )

    household_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("household.household_id"))

    transportation_class: Mapped[TransportationClass | None] = relationship(
        "TransportationClass",
        primaryjoin="HouseholdContent.transportation_class_id == TransportationClass.transportation_class_id",
        back_populates="household_content",
    )

    household: Mapped[Household | None] = relationship(
        "Household",
        primaryjoin="HouseholdContent.household_id == Household.household_id",
        back_populates="household_content",
    )

    def __repr__(self) -> str:
        return (
            f"<HouseholdContent(transportation_class_id='{self.transportation_class_id!s}', "
            f"household_id='{self.household_id!s}')>"
        )
